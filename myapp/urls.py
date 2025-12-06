from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout_page, name='checkout'),
    path('create-stripe-session/', views.create_stripe_checkout_session, name='create_stripe_session'),
    
    # ---------------- Razorpay ----------------
    path('create-razorpay-order/', views.create_razorpay_order, name='create_razorpay_order'),
    
    # Success page
    path('order-success/', views.home, name='order_success'),
]