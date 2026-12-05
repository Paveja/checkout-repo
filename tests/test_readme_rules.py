import unittest
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP

from checkout import Item, price_order


def expected_receipt(subtotal, coupon=None):
    discount = 0
    if coupon is not None:
        code = coupon.upper()
        if code == "SAVE10":
            discount = int((Decimal(subtotal) * Decimal("0.10")).quantize(
                Decimal("1"), rounding=ROUND_DOWN))
        elif code == "FLAT200" and subtotal >= 100_000:
            discount = 20_000
        else:
            raise ValueError("unknown or ineligible coupon")
    goods = subtotal - discount
    tax = int((Decimal(goods) * Decimal("0.18")).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP))
    shipping = 0 if goods >= 99_900 else 7_900
    return subtotal, discount, tax, shipping, goods + tax + shipping


def receipt_values(receipt):
    return (receipt.subtotal, receipt.discount, receipt.tax,
            receipt.shipping, receipt.total)


class ReadmePricingTests(unittest.TestCase):
    def test_ac1_ac2_ac8_tc001_mixed_basket(self):
        receipt = price_order([
            Item("Cable", 123, 3),
            Item("Adapter", 456, 2),
            Item("Free sample", 0, 7),
        ])
        self.assertEqual(receipt_values(receipt), (1_281, 0, 231, 7_900, 9_412))
        for value in receipt_values(receipt):
            self.assertIs(type(value), int)

    def test_ac1_ac2_ac8_tc001_large_integer_arithmetic(self):
        price = 10**18 + 9
        receipt = price_order([Item("Bulk", price, 3)], coupon="SAVE10")
        self.assertEqual(receipt_values(receipt), expected_receipt(price * 3, "SAVE10"))
        for value in receipt_values(receipt):
            self.assertIs(type(value), int)

    def test_ac3_tc002_coupon_case_variants(self):
        for coupon in ("SAVE10", "save10", "SaVe10", "FLAT200", "flat200", "FlAt200"):
            with self.subTest(coupon=coupon):
                receipt = price_order([Item("Goods", 200_000, 1)], coupon=coupon)
                self.assertEqual(receipt_values(receipt), expected_receipt(200_000, coupon))

    def test_ac3_ac12_tc002_combined_codes_do_not_stack(self):
        for coupon in ("SAVE10,FLAT200", "SAVE10 FLAT200", "SAVE10+FLAT200"):
            with self.subTest(coupon=coupon):
                with self.assertRaises(ValueError):
                    price_order([Item("Goods", 200_000, 1)], coupon=coupon)

    def test_ac4_tc003_save10_floor_boundaries(self):
        for subtotal in (*range(21), 10**18 + 9):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="SAVE10")
                self.assertEqual(receipt.discount, expected_receipt(subtotal, "SAVE10")[1])

    def test_ac4_tc003_save10_rounds_after_aggregating_items(self):
        receipt = price_order([Item("A", 9, 1), Item("B", 1, 1)], coupon="SAVE10")
        self.assertEqual(receipt_values(receipt), (10, 1, 2, 7_900, 7_911))

    def test_ac5_ac12_tc002_flat200_eligibility_boundary(self):
        with self.assertRaises(ValueError):
            price_order([Item("Goods", 99_999, 1)], coupon="FLAT200")
        for subtotal in (100_000, 100_001):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="FLAT200")
                self.assertEqual(receipt.discount, 20_000)

    def test_ac2_ac5_tc002_flat200_eligibility_uses_basket_subtotal(self):
        receipt = price_order([Item("A", 25_000, 2), Item("B", 50_000, 1)], coupon="FLAT200")
        self.assertEqual((receipt.subtotal, receipt.discount), (100_000, 20_000))

    def test_ac6_tc004_shipping_boundary_without_coupon(self):
        for subtotal, shipping in ((99_899, 7_900), (99_900, 0), (99_901, 0)):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)])
                self.assertEqual(receipt.shipping, shipping)

    def test_ac4_ac6_tc004_shipping_boundary_with_save10(self):
        for subtotal, goods, shipping in (
            (110_998, 99_899, 7_900),
            (110_999, 99_900, 0),
            (111_000, 99_900, 0),
            (111_001, 99_901, 0),
        ):
            with self.subTest(subtotal=subtotal, goods=goods):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="SAVE10")
                self.assertEqual(receipt.subtotal - receipt.discount, goods)
                self.assertEqual(receipt.shipping, shipping)

    def test_ac5_ac6_tc004_shipping_boundary_with_flat200(self):
        for subtotal, shipping in ((119_899, 7_900), (119_900, 0), (119_901, 0)):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="FLAT200")
                self.assertEqual(receipt.shipping, shipping)

    def test_ac7_tc005_tax_rounding_residues_without_coupon(self):
        for goods in range(101):
            with self.subTest(goods=goods):
                receipt = price_order([Item("Goods", goods, 1)])
                self.assertEqual(receipt.tax, expected_receipt(goods)[2])

    def test_ac4_ac7_tc005_tax_rounding_residues_after_save10(self):
        for subtotal in range(113):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="SAVE10")
                self.assertEqual(receipt.tax, expected_receipt(subtotal, "SAVE10")[2])

    def test_ac5_ac7_tc005_tax_rounding_residues_after_flat200(self):
        for subtotal in range(100_000, 100_101):
            with self.subTest(subtotal=subtotal):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon="FLAT200")
                self.assertEqual(receipt.tax, expected_receipt(subtotal, "FLAT200")[2])

    def test_ac7_tc005_tax_half_up_ties_are_explicit(self):
        for subtotal, coupon, tax in (
            (24, None, 4), (25, None, 5), (26, None, 5),
            (74, None, 13), (75, None, 14), (76, None, 14),
            (27, "SAVE10", 5), (83, "SAVE10", 14),
            (100_025, "FLAT200", 14_405),
            (100_075, "FLAT200", 14_414),
        ):
            with self.subTest(subtotal=subtotal, coupon=coupon):
                receipt = price_order([Item("Goods", subtotal, 1)], coupon=coupon)
                self.assertEqual(receipt.tax, tax)

    def test_ac7_tc005_shipping_is_not_taxed_or_used_for_free_shipping(self):
        receipt = price_order([Item("Goods", 90_000, 1)])
        self.assertEqual((receipt.tax, receipt.shipping, receipt.total),
                         (16_200, 7_900, 114_100))

    def test_ac1_ac4_to_ac8_ac12_tc006_coupon_amount_matrix(self):
        amounts = (
            0, 1, 9, 10, 24, 25, 26, 74, 75, 76,
            99_899, 99_900, 99_901, 99_999, 100_000, 100_001,
            110_998, 110_999, 111_000, 111_001,
            119_899, 119_900, 119_901, 10**18 + 9,
        )
        for subtotal in amounts:
            for coupon in (None, "SAVE10", "FLAT200"):
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    if coupon == "FLAT200" and subtotal < 100_000:
                        with self.assertRaises(ValueError):
                            price_order([Item("Goods", subtotal, 1)], coupon=coupon)
                        continue
                    receipt = price_order([Item("Goods", subtotal, 1)], coupon=coupon)
                    self.assertEqual(receipt_values(receipt), expected_receipt(subtotal, coupon))
                    for value in receipt_values(receipt):
                        self.assertIs(type(value), int)

    def test_ac8_tc006_total_combines_coupon_tax_and_shipping(self):
        for coupon, expected in (
            ("SAVE10", (100_000, 10_000, 16_200, 7_900, 114_100)),
            ("FLAT200", (100_000, 20_000, 14_400, 7_900, 102_300)),
        ):
            with self.subTest(coupon=coupon):
                receipt = price_order([Item("Goods", 100_000, 1)], coupon=coupon)
                self.assertEqual(receipt.total, expected[4])

    def test_ac9_tc007_empty_order_with_each_coupon(self):
        for coupon in (None, "SAVE10", "FLAT200"):
            with self.subTest(coupon=coupon):
                with self.assertRaises(ValueError):
                    price_order([], coupon=coupon)

    def test_ac10_tc007_quantity_validation(self):
        for quantity in (-1, 0, 0.5, 1.0, "1", None, True, False):
            with self.subTest(quantity=quantity):
                with self.assertRaises((ValueError, TypeError)):
                    Item("Goods", 100, quantity)
        for quantity in (1, 2, 10**18):
            with self.subTest(quantity=quantity):
                receipt = price_order([Item("Goods", 100, quantity)])
                self.assertEqual(receipt.subtotal, 100 * quantity)

    def test_ac11_tc007_unit_price_validation(self):
        for price in (-1, -100, 0.5, 1.0, "1", None, True, False):
            with self.subTest(price=price):
                with self.assertRaises((ValueError, TypeError)):
                    Item("Goods", price, 1)
        for price in (0, 1, 10**18):
            with self.subTest(price=price):
                receipt = price_order([Item("Goods", price, 1)])
                self.assertEqual(receipt.subtotal, price)

    def test_ac1_ac8_ac11_tc007_zero_price_order_with_save10(self):
        for coupon in (None, "SAVE10"):
            with self.subTest(coupon=coupon):
                receipt = price_order([Item("Free sample", 0, 1)], coupon=coupon)
                self.assertEqual(receipt_values(receipt), (0, 0, 0, 7_900, 7_900))

    def test_ac12_tc002_unknown_coupons(self):
        for coupon in ("", "UNKNOWN", "save11"):
            with self.subTest(coupon=coupon):
                with self.assertRaises(ValueError):
                    price_order([Item("Goods", 200_000, 1)], coupon=coupon)
