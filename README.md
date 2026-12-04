# checkout-service

A small order pricing library. Standard library only, Python 3.9+.

All money values are integers in paise (100 paise = ₹1).

## Pricing rules

1. **Subtotal** is the sum of unit price × quantity over all items.
2. **Coupons** (at most one per order, codes are case-insensitive):
   - `SAVE10`: 10% off the subtotal, rounded down to the paisa.
   - `FLAT200`: ₹200 off, only if the subtotal is at least ₹1,000.
3. **Shipping** is ₹79. It is free when the amount payable for goods,
   after any coupon discount, is ₹999 or more.
4. **Tax** is 18% on the discounted goods amount, rounded half up.
   Shipping is not taxed.
5. **Total** = discounted goods + tax + shipping.

## Input rules

- An order needs at least one item.
- Quantity is a positive integer. Unit price is a non-negative integer.
- Unknown or ineligible coupons raise `ValueError`.

## Usage

```python
from checkout import Item, price_order

price_order([Item("Keyboard", 149900, 1)], coupon="SAVE10")
```

## Tests

    python -m unittest discover -s tests
