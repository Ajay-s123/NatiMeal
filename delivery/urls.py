from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('logout/', views.logout, name='logout'),

    # Admin
    path('admin-panel/', views.admin_home, name='admin_home'),
    path('admin-panel/restaurants/', views.show_restaurants, name='show_restaurants'),
    path('admin-panel/restaurants/add/', views.add_restaurant, name='add_restaurant'),
    path('admin-panel/restaurants/update/<int:restaurant_id>/', views.update_restaurant, name='update_restaurant'),
    path('admin-panel/restaurants/delete/<int:restaurant_id>/', views.delete_restaurant, name='delete_restaurant'),
    path('admin-panel/menu/<int:restaurant_id>/', views.manage_menu, name='manage_menu'),
    path('admin-panel/menu/<int:restaurant_id>/delete-item/<int:item_id>/', views.delete_item, name='delete_item'),

    # Customer
    path('home/', views.customer_home, name='customer_home'),
    path('menu/<int:restaurant_id>/', views.view_menu, name='view_menu'),
    path('cart/', views.show_cart, name='show_cart'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.payment_success, name='payment_success'),
    path('order-history/', views.order_history, name='order_history'),
]
