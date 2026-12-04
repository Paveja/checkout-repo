from dataclasses import dataclass


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(frozen=True)
class Item:
    name: str
    unit_price: int
    quantity: int

    def __post_init__(self):
        if not _is_int(self.unit_price) or self.unit_price < 0:
            raise ValueError("unit_price must be a non-negative integer")
        if not _is_int(self.quantity) or self.quantity <= 0:
            raise ValueError("quantity must be a positive integer")


@dataclass(frozen=True)
class Receipt:
    subtotal: int
    discount: int
    tax: int
    shipping: int
    total: int
