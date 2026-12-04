import unittest

from checkout import Item, price_order


class PriceOrderTests(unittest.TestCase):
    def test_small_order_pays_shipping(self):
        r = price_order([Item("Cable", 20_000, 2)])
        self.assertEqual((r.subtotal, r.tax, r.shipping, r.total),
                         (40_000, 7_200, 7_900, 55_100))

    def test_large_order_ships_free(self):
        r = price_order([Item("Keyboard", 150_000, 1)])
        self.assertEqual((r.shipping, r.total), (0, 177_000))

    def test_save10(self):
        r = price_order([Item("Monitor", 500_000, 1)], coupon="save10")
        self.assertEqual((r.discount, r.total), (50_000, 531_000))

    def test_flat200_below_minimum(self):
        with self.assertRaises(ValueError):
            price_order([Item("Mouse", 50_000, 1)], coupon="FLAT200")

    def test_empty_order(self):
        with self.assertRaises(ValueError):
            price_order([])

    def test_zero_quantity(self):
        with self.assertRaises(ValueError):
            Item("Mouse", 50_000, 0)


if __name__ == "__main__":
    unittest.main()
