from .models import CartItem
from decimal import Decimal

def get_cart_items(request):
    session_key = request.session.session_key or request.session.create() or request.session.session_key
    items = CartItem.objects.filter(session_key=session_key)
    subtotal = sum([i.line_total() for i in items]) if items.exists() else Decimal('0.00')
    return items, subtotal