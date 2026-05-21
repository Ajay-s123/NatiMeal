from django.db import models


class Customer(models.Model):
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255)
    email = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    address = models.CharField(max_length=200)


class Restaurant(models.Model):
    name = models.CharField(max_length=100)
    picture = models.URLField(max_length=400, default='https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=400')
    cuisine = models.CharField(max_length=100)
    rating = models.FloatField()

    def __str__(self):
        return self.name


class Item(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=300)
    price = models.FloatField()
    vegetarian = models.BooleanField(default=False)
    picture = models.URLField(max_length=400, default='https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=400')

    def __str__(self):
        return self.name


class Cart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='cart')
    items = models.ManyToManyField(Item, related_name='carts', blank=True)

    def total_price(self):
        return sum(item.price for item in self.items.all())


class Order(models.Model):
    PAYMENT_STATUS = [('pending', 'Pending'), ('success', 'Success')]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    items = models.ManyToManyField(Item, related_name='orders')
    total_price = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    razorpay_order_id = models.CharField(max_length=100, blank=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='pending')
