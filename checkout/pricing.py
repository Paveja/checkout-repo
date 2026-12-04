from .coupons import discount_for
from .models import Receipt

SHIPPING_FEE = 7_900
FREE_SHIPPING_THRESHOLD = 99_900
TAX_PERCENT = 18


def _shipping_for(amount):
    return 0 if amount >= FREE_SHIPPING_THRESHOLD else SHIPPING_FEE


def _tax_for(amount):
    return (amount * TAX_PERCENT + 50) // 100


def price_order(items, coupon=None):
    items = list(items)
    if not items:
        raise ValueError("order needs at least one item")

    subtotal = sum(item.unit_price * item.quantity for item in items)
    discount = discount_for(coupon, subtotal)
    goods = subtotal - discount
    tax = _tax_for(goods)
    shipping = _shipping_for(subtotal)

    return Receipt(subtotal, discount, tax, shipping, goods + tax + shipping)
