FLAT200_MINIMUM = 100_000
FLAT200_VALUE = 20_000


def discount_for(code, subtotal):
    if code is None:
        return 0
    code = code.upper()
    if code == "SAVE10":
        return subtotal * 10 // 100
    if code == "FLAT200":
        if subtotal < FLAT200_MINIMUM:
            raise ValueError("FLAT200 needs a subtotal of at least 100000 paise")
        return FLAT200_VALUE
    raise ValueError(f"unknown coupon: {code}")
