from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import razorpay
from .models import Customer, Restaurant, Item, Cart, Order


def _get_customer(request):
    username = request.session.get('username')
    if not username:
        return None
    return Customer.objects.filter(username=username).first()


# ── Landing ──────────────────────────────────────────────────────────────────

def index(request):
    return render(request, 'delivery/index.html')


# ── Auth ─────────────────────────────────────────────────────────────────────

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password')
        email = request.POST.get('email').strip()
        mobile = request.POST.get('mobile').strip()
        address = request.POST.get('address').strip()

        if Customer.objects.filter(username=username).exists():
            return render(request, 'delivery/signup.html', {'error': 'Username already taken.'})

        Customer.objects.create(
            username=username,
            password=make_password(password),
            email=email,
            mobile=mobile,
            address=address,
        )
        return redirect('signin')
    return render(request, 'delivery/signup.html')


def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password')

        customer = Customer.objects.filter(username=username).first()
        if customer and check_password(password, customer.password):
            request.session['username'] = username
            if username == 'admin':
                return redirect('admin_home')
            return redirect('customer_home')
        return render(request, 'delivery/signin.html', {'error': 'Invalid username or password.'})
    return render(request, 'delivery/signin.html')


def logout(request):
    request.session.flush()
    return redirect('signin')


# ── Admin ─────────────────────────────────────────────────────────────────────

def admin_home(request):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    return render(request, 'delivery/admin_home.html')


def show_restaurants(request):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    restaurants = Restaurant.objects.all()
    return render(request, 'delivery/show_restaurants.html', {'restaurantList': restaurants})


def add_restaurant(request):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    if request.method == 'POST':
        name = request.POST.get('name').strip()
        if Restaurant.objects.filter(name=name).exists():
            return render(request, 'delivery/add_restaurant.html', {'error': 'Restaurant already exists.'})
        Restaurant.objects.create(
            name=name,
            picture=request.POST.get('picture').strip(),
            cuisine=request.POST.get('cuisine').strip(),
            rating=float(request.POST.get('rating')),
        )
        return redirect('show_restaurants')
    return render(request, 'delivery/add_restaurant.html')


def update_restaurant(request, restaurant_id):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    if request.method == 'POST':
        restaurant.name = request.POST.get('name').strip()
        restaurant.picture = request.POST.get('picture').strip()
        restaurant.cuisine = request.POST.get('cuisine').strip()
        restaurant.rating = float(request.POST.get('rating'))
        restaurant.save()
        return redirect('show_restaurants')
    return render(request, 'delivery/update_restaurant.html', {'restaurant': restaurant})


def delete_restaurant(request, restaurant_id):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    if request.method == 'POST':
        restaurant.delete()
        return redirect('show_restaurants')
    return render(request, 'delivery/delete_restaurant.html', {'restaurant': restaurant})


def manage_menu(request, restaurant_id):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    if request.method == 'POST':
        name = request.POST.get('name').strip()
        description = request.POST.get('description').strip()
        price = float(request.POST.get('price'))
        vegetarian = request.POST.get('vegetarian') == 'on'
        picture = request.POST.get('picture').strip()
        Item.objects.create(
            restaurant=restaurant,
            name=name,
            description=description,
            price=price,
            vegetarian=vegetarian,
            picture=picture,
        )
        return redirect('manage_menu', restaurant_id=restaurant_id)
    items = restaurant.items.all()
    return render(request, 'delivery/manage_menu.html', {'restaurant': restaurant, 'itemList': items})


def delete_item(request, restaurant_id, item_id):
    if request.session.get('username') != 'admin':
        return redirect('signin')
    item = get_object_or_404(Item, id=item_id)
    item.delete()
    return redirect('manage_menu', restaurant_id=restaurant_id)


# ── Customer ──────────────────────────────────────────────────────────────────

def customer_home(request):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    restaurants = Restaurant.objects.all()
    cart = Cart.objects.filter(customer=customer).first()
    cart_count = cart.items.count() if cart else 0
    return render(request, 'delivery/customer_home.html', {
        'restaurantList': restaurants,
        'cart_count': cart_count,
    })


def view_menu(request, restaurant_id):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    items = restaurant.items.all()
    cart = Cart.objects.filter(customer=customer).first()
    cart_count = cart.items.count() if cart else 0
    return render(request, 'delivery/customer_menu.html', {
        'restaurant': restaurant,
        'itemList': items,
        'cart_count': cart_count,
    })


def add_to_cart(request, item_id):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    item = get_object_or_404(Item, id=item_id)
    cart, _ = Cart.objects.get_or_create(customer=customer)
    cart.items.add(item)
    return redirect('view_menu', restaurant_id=item.restaurant.id)


def show_cart(request):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    cart = Cart.objects.filter(customer=customer).first()
    items = cart.items.all() if cart else []
    total = cart.total_price() if cart else 0
    return render(request, 'delivery/cart.html', {
        'itemList': items,
        'total_price': total,
        'cart_count': len(items) if hasattr(items, '__len__') else cart.items.count() if cart else 0,
    })


def remove_from_cart(request, item_id):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    cart = Cart.objects.filter(customer=customer).first()
    if cart:
        item = get_object_or_404(Item, id=item_id)
        cart.items.remove(item)
    return redirect('show_cart')


def checkout(request):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    cart = Cart.objects.filter(customer=customer).first()
    items = cart.items.all() if cart else []
    total = cart.total_price() if cart else 0
    if total == 0:
        return redirect('show_cart')

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    rz_order = client.order.create({
        'amount': int(total * 100),  # paise
        'currency': 'INR',
        'payment_capture': 1,
    })

    return render(request, 'delivery/checkout.html', {
        'cart_items': items,
        'total_price': total,
        'cart_count': cart.items.count() if cart else 0,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_order_id': rz_order['id'],
        'amount_paise': int(total * 100),
    })


@csrf_exempt
def payment_success(request):
    # Session may be lost after Razorpay redirect — read username from POST fallback
    username = request.session.get('username') or request.POST.get('username', '')
    customer = Customer.objects.filter(username=username).first() if username else None

    if not customer:
        return redirect('signin')

    if request.method != 'POST':
        return redirect('checkout')

    rz_order_id  = request.POST.get('razorpay_order_id', '')
    rz_payment_id = request.POST.get('razorpay_payment_id', '')
    rz_signature  = request.POST.get('razorpay_signature', '')

    # Verify signature — treat any failure as pending, never crash
    payment_status = 'pending'
    if rz_payment_id and rz_signature:
        try:
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            client.utility.verify_payment_signature({
                'razorpay_order_id': rz_order_id,
                'razorpay_payment_id': rz_payment_id,
                'razorpay_signature': rz_signature,
            })
            payment_status = 'success'
        except Exception:
            payment_status = 'pending'

    cart = Cart.objects.filter(customer=customer).first()
    items = list(cart.items.all()) if cart else []
    total = cart.total_price() if cart else 0

    order = Order.objects.create(
        customer=customer,
        total_price=total,
        razorpay_order_id=rz_order_id,
        payment_status=payment_status,
    )
    if items:
        order.items.set(items)
    if cart:
        cart.items.clear()

    # Restore session in case it was lost
    request.session['username'] = username

    return render(request, 'delivery/orders.html', {'order': order, 'cart_items': items})


def order_history(request):
    customer = _get_customer(request)
    if not customer:
        return redirect('signin')
    orders = Order.objects.filter(customer=customer).order_by('-created_at')
    cart = Cart.objects.filter(customer=customer).first()
    cart_count = cart.items.count() if cart else 0
    return render(request, 'delivery/order_history.html', {'orders': orders, 'cart_count': cart_count})
