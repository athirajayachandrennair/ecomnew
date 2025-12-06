from decimal import Decimal
import stripe, razorpay, json
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .models import Product, CartItem, Order
from .forms import CheckoutForm
from .utils import get_cart_items

stripe.api_key = settings.STRIPE_SECRET_KEY
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def home(request):
    products = Product.objects.filter(active=True)
    return render(request, 'home.html', {'products': products})

def product_detail(request, slug):
    p = get_object_or_404(Product, slug=slug, active=True)
    return render(request, 'product_detail.html', {'product': p})

def add_to_cart(request, product_id):
    session_key = request.session.session_key or request.session.create() or request.session.session_key
    product = get_object_or_404(Product, pk=product_id)
    obj, created = CartItem.objects.get_or_create(session_key=session_key, product=product)
    if not created:
        obj.quantity += 1
        obj.save()
    return redirect('cart')

def remove_from_cart(request, item_id):
    session_key = request.session.session_key
    CartItem.objects.filter(pk=item_id, session_key=session_key).delete()
    return redirect('cart')

def cart_view(request):
    items, subtotal = get_cart_items(request)
    return render(request, 'cart.html', {'items': items, 'subtotal': subtotal})

def checkout_page(request):
    items, subtotal = get_cart_items(request)
    form = CheckoutForm()
    return render(request, 'checkout.html', {'items': items, 'subtotal': subtotal, 'form': form, 'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY})

# ----- Stripe: create Checkout Session -----

import logging
logger = logging.getLogger(__name__)


def create_stripe_checkout_session(request):
    if request.method != "POST":
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    items, subtotal = get_cart_items(request)
    if subtotal <= 0:
        return JsonResponse({'error': 'Cart empty'}, status=400)

    try:
        line_items = []
        for item in items:
            line_items.append({
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': item.product.name},
                    'unit_amount': int(item.product.price * 100),
                },
                'quantity': item.quantity,
            })

        # ensure stripe key is set
        if not stripe.api_key:
            raise Exception("Stripe API key not configured on server (stripe.api_key is empty)")

        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=request.build_absolute_uri('/order-success/?session_id={CHECKOUT_SESSION_ID}'),
            cancel_url=request.build_absolute_uri('/cart/'),
        )
        return JsonResponse({'id': session.id})
    except Exception as e:
        logger.exception("Stripe checkout creation failed")
        return JsonResponse({'error': str(e)}, status=400)


def create_razorpay_order(request):
    if request.method != "POST":
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    items, subtotal = get_cart_items(request)
    if subtotal <= 0:
        return JsonResponse({'error': 'Cart empty'}, status=400)

    try:
        amount_paisa = int(subtotal * 100)  # INR paise

        # make sure keys are set
        if not (settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET):
            raise Exception("Razorpay keys not configured on server (RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET)")

        razor_order = razorpay_client.order.create({
            'amount': amount_paisa,
            'currency': 'INR',
            'payment_capture': '1'
        })

        # Save a pending Order with razorpay_order_id
        order = Order.objects.create(name='', email='', address='', total=subtotal, razorpay_order_id=razor_order['id'])

        return JsonResponse({
            'razorpay_order_id': razor_order['id'],
            'amount': amount_paisa,
            'key_id': settings.RAZORPAY_KEY_ID,
            'order_id': order.id
        })
    except Exception as e:
        logger.exception("Razorpay order creation failed")
        return JsonResponse({'error': str(e)}, status=400)