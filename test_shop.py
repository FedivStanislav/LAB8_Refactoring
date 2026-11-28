import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from shop import TechShop


class TechShopTests(unittest.TestCase):
    def setUp(self):
        self.shop = TechShop()

    def get_checkout(self):
        """Отримати результат без виведення підсумку в термінал."""
        with redirect_stdout(StringIO()):
            return self.shop.checkout()

    def checkout_for_amount(self, amount):
        """Тестовий товар для перевірки точних граничних сум."""
        self.shop.catalog["TEST"] = {
            "name": "Тестовий товар",
            "price": Decimal(amount),
        }
        self.shop.cart = {}
        self.shop.add_to_cart("TEST", 1)
        return self.get_checkout()

    def test_catalog_contains_five_products(self):
        self.assertEqual(len(self.shop.catalog), 5)

    def test_add_product(self):
        self.shop.add_to_cart("NB15", 1)
        self.assertEqual(self.shop.cart, {"NB15": 1})

    def test_repeated_addition_increases_quantity(self):
        self.shop.add_to_cart("NCC", 2)
        self.shop.add_to_cart("NCC", 3)
        self.assertEqual(self.shop.cart, {"NCC": 5})

    def test_code_normalization_and_string_quantity(self):
        self.shop.add_to_cart(" nb15 ", "2")
        self.assertEqual(self.shop.cart, {"NB15": 2})

    def test_unknown_product_does_not_change_cart(self):
        self.shop.add_to_cart("NCC", 1)
        before = self.shop.cart.copy()

        with self.assertRaises(ValueError):
            self.shop.add_to_cart("UNKNOWN", 2)

        self.assertEqual(self.shop.cart, before)

    def test_invalid_quantities_do_not_change_cart(self):
        invalid_values = [
            0, -1, 1.5, True, None,
            "", "abc", "1.5", "0", "-2",
        ]
        self.shop.add_to_cart("NCC", 1)
        before = self.shop.cart.copy()

        for quantity in invalid_values:
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    self.shop.add_to_cart("NCC", quantity)

                self.assertEqual(self.shop.cart, before)

    def test_empty_checkout_is_unavailable(self):
        output = StringIO()

        with redirect_stdout(output):
            result = self.shop.checkout()

        self.assertIsNone(result)
        self.assertIn("кошик порожній", output.getvalue())
        self.assertNotIn("Доставка:", output.getvalue())

    def test_empty_cart_display(self):
        output = StringIO()

        with redirect_stdout(output):
            self.shop.show_cart()

        self.assertIn("Кошик порожній.", output.getvalue())
        self.assertNotIn("Доставка:", output.getvalue())

    def test_no_discount_and_paid_delivery(self):
        self.shop.add_to_cart("NCC", 1)
        result = self.get_checkout()

        self.assertEqual(result["subtotal"], Decimal("399.00"))
        self.assertEqual(result["discount_rate"], Decimal("0.00"))
        self.assertEqual(result["discount"], Decimal("0.00"))
        self.assertEqual(result["delivery"], Decimal("150.00"))
        self.assertEqual(result["total"], Decimal("549.00"))

    def test_laptop_order(self):
        self.shop.add_to_cart("NB15", 1)
        result = self.get_checkout()

        self.assertEqual(result["subtotal"], Decimal("35999.00"))
        self.assertEqual(result["discount_rate"], Decimal("0.10"))
        self.assertEqual(result["discount"], Decimal("3599.90"))
        self.assertEqual(
            result["after_discount"], Decimal("32399.10")
        )
        self.assertEqual(result["delivery"], Decimal("0.00"))
        self.assertEqual(result["total"], Decimal("32399.10"))

    def test_discount_thresholds(self):
        cases = [
            ("9999.99", "0.00", "0.00", "9999.99"),
            ("10000.00", "0.05", "500.00", "9500.00"),
            ("10000.01", "0.05", "500.00", "9500.01"),
            ("29999.99", "0.05", "1500.00", "28499.99"),
            ("30000.00", "0.10", "3000.00", "27000.00"),
            ("30000.01", "0.10", "3000.00", "27000.01"),
        ]

        for amount, rate, discount, after in cases:
            with self.subTest(amount=amount):
                result = self.checkout_for_amount(amount)

                self.assertEqual(
                    result["discount_rate"], Decimal(rate)
                )
                self.assertEqual(
                    result["discount"], Decimal(discount)
                )
                self.assertEqual(
                    result["after_discount"], Decimal(after)
                )

    def test_delivery_threshold_after_discount(self):
        cases = [
            ("21052.62", "19999.99", "150.00"),
            ("21052.63", "20000.00", "0.00"),
            ("21052.64", "20000.01", "0.00"),
        ]

        for amount, after, delivery in cases:
            with self.subTest(amount=amount):
                result = self.checkout_for_amount(amount)

                self.assertEqual(
                    result["after_discount"], Decimal(after)
                )
                self.assertEqual(
                    result["delivery"], Decimal(delivery)
                )
                self.assertEqual(
                    result["total"],
                    Decimal(after) + Decimal(delivery),
                )

    def test_discount_rounding_half_up(self):
        result = self.checkout_for_amount("10000.10")

        # 10000.10 × 5% = 500.005 → 500.01
        self.assertEqual(result["discount"], Decimal("500.01"))
        self.assertEqual(
            result["after_discount"], Decimal("9500.09")
        )
        self.assertEqual(result["total"], Decimal("9650.09"))

    def test_multiple_products_and_line_totals(self):
        self.shop.add_to_cart("NCC", 2)
        self.shop.add_to_cart("NM1", 1)
        result = self.get_checkout()

        self.assertEqual(result["item_count"], 3)
        self.assertEqual(len(result["items"]), 2)
        self.assertEqual(result["subtotal"], Decimal("1597.00"))
        self.assertEqual(result["total"], Decimal("1747.00"))

        lines = {
            item["code"]: item for item in result["items"]
        }
        self.assertEqual(
            lines["NCC"]["line_total"], Decimal("798.00")
        )
        self.assertEqual(
            lines["NM1"]["line_total"], Decimal("799.00")
        )

    def test_checkout_does_not_change_cart(self):
        self.shop.add_to_cart("NB15", 1)
        before = self.shop.cart.copy()

        first = self.get_checkout()
        second = self.get_checkout()

        self.assertEqual(self.shop.cart, before)
        self.assertEqual(first, second)

    def test_cart_and_checkout_show_same_financial_summary(self):
        for amount in ["399.00", "15000.00", "35999.00"]:
            with self.subTest(amount=amount):
                self.checkout_for_amount(amount)

                cart_output = StringIO()
                checkout_output = StringIO()

                with redirect_stdout(cart_output):
                    self.shop.show_cart()

                with redirect_stdout(checkout_output):
                    self.shop.checkout()

                prefixes = (
                    "Сума товарів:",
                    "Знижка (",
                    "Після знижки:",
                    "Доставка:",
                    "До сплати:",
                )

                cart_summary = [
                    line
                    for line in cart_output.getvalue().splitlines()
                    if line.startswith(prefixes)
                ]
                checkout_summary = [
                    line
                    for line in checkout_output.getvalue().splitlines()
                    if line.startswith(prefixes)
                ]

                self.assertEqual(len(cart_summary), 5)
                self.assertEqual(cart_summary, checkout_summary)

    def test_catalog_display_contains_all_products(self):
        output = StringIO()

        with redirect_stdout(output):
            self.shop.show_catalog()

        for code, product in self.shop.catalog.items():
            with self.subTest(code=code):
                self.assertIn(code, output.getvalue())
                self.assertIn(product["name"], output.getvalue())
                self.assertIn(
                    f"{product['price']:.2f}", output.getvalue()
                )

    def test_menu_handles_unknown_option_and_exit(self):
        output = StringIO()

        with patch("builtins.input", side_effect=["9", "0"]):
            with redirect_stdout(output):
                self.shop.run()

        self.assertIn("Невідомий пункт меню", output.getvalue())
        self.assertIn("Роботу завершено.", output.getvalue())

    def test_menu_adds_product_and_shows_checkout(self):
        output = StringIO()
        answers = ["2", "NB15", "1", "4", "0"]

        with patch("builtins.input", side_effect=answers):
            with redirect_stdout(output):
                self.shop.run()

        self.assertEqual(self.shop.cart, {"NB15": 1})
        self.assertIn("Товар додано до кошика.", output.getvalue())
        self.assertIn(
            "До сплати: 32399.10 грн", output.getvalue()
        )

    def test_menu_handles_invalid_product(self):
        output = StringIO()
        answers = ["2", "UNKNOWN", "1", "0"]

        with patch("builtins.input", side_effect=answers):
            with redirect_stdout(output):
                self.shop.run()

        self.assertEqual(self.shop.cart, {})
        self.assertIn(
            "Помилка: Товар із таким кодом не знайдено.",
            output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()