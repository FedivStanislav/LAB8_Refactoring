from decimal import Decimal, ROUND_HALF_UP


class PricingPolicy:
    @staticmethod
    def calculate_totals(subtotal):
        if subtotal >= Decimal("30000"):
            discount_rate = Decimal("0.10")
        elif subtotal >= Decimal("10000"):
            discount_rate = Decimal("0.05")
        else:
            discount_rate = Decimal("0")

        discount = (subtotal * discount_rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        after_discount = subtotal - discount

        if after_discount >= Decimal("20000"):
            delivery = Decimal("0.00")
        else:
            delivery = Decimal("150.00")

        total = after_discount + delivery
        return discount_rate, discount, after_discount, delivery, total


class TechShop:
    def __init__(self):
        self.catalog = {
            "NB15": {
                "name": "NovaBook 15",
                "price": Decimal("35999.00"),
            },
            "NPX": {
                "name": "NovaPhone X",
                "price": Decimal("21999.00"),
            },
            "NC65": {
                "name": "NovaCharge 65",
                "price": Decimal("1499.00"),
            },
            "NCC": {
                "name": "NovaCable C",
                "price": Decimal("399.00"),
            },
            "NM1": {
                "name": "NovaMouse",
                "price": Decimal("799.00"),
            },
        }
        self.cart = {}
        self.pricing_policy = PricingPolicy()

    def show_catalog(self):
        print("\n=== Каталог товарів ===")
        for code, product in self.catalog.items():
            print(
                f"{code}: {product['name']} — "
                f"{product['price']:.2f} грн"
            )

    def add_to_cart(self, code, quantity):
        code = code.strip().upper()

        if code not in self.catalog:
            raise ValueError("Товар із таким кодом не знайдено.")

        if isinstance(quantity, str):
            try:
                quantity = int(quantity)
            except ValueError:
                raise ValueError(
                    "Кількість повинна бути додатним цілим числом."
                ) from None
        elif type(quantity) is not int:
            raise ValueError(
                "Кількість повинна бути додатним цілим числом."
            )

        if quantity <= 0:
            raise ValueError(
                "Кількість повинна бути додатним цілим числом."
            )

        self.cart[code] = self.cart.get(code, 0) + quantity

    def calculate_totals(self, subtotal):
        return self.pricing_policy.calculate_totals(subtotal)

    def build_cart_items(self):
        items = []

        for code, quantity in self.cart.items():
            product = self.catalog[code]
            items.append(
                {
                    "code": code,
                    "name": product["name"],
                    "quantity": quantity,
                    "price": product["price"],
                    "line_total": product["price"] * quantity,
                }
            )

        return items

    def print_items(self, items):
        for item in items:
            print(
                f"{item['name']}: {item['quantity']} шт. × "
                f"{item['price']:.2f} грн = {item['line_total']:.2f} грн"
            )

    def print_totals(self, summary):
        print(f"Сума товарів: {summary['subtotal']:.2f} грн")
        print(
            f"Знижка ({summary['discount_rate'] * 100:.0f}%): "
            f"{summary['discount']:.2f} грн"
        )
        print(f"Після знижки: {summary['after_discount']:.2f} грн")
        print(f"Доставка: {summary['delivery']:.2f} грн")
        print(f"До сплати: {summary['total']:.2f} грн")

    def build_summary(self):
        items = self.build_cart_items()
        subtotal = sum(
            (item["line_total"] for item in items),
            Decimal("0.00"),
        )
        item_count = sum(item["quantity"] for item in items)
        discount_rate, discount, after_discount, delivery, total = (
            self.calculate_totals(subtotal)
        )

        return {
            "items": items,
            "item_count": item_count,
            "subtotal": subtotal,
            "discount_rate": discount_rate,
            "discount": discount,
            "after_discount": after_discount,
            "delivery": delivery,
            "total": total,
        }

    def show_cart(self):
        print("\n=== Кошик ===")

        if not self.cart:
            print("Кошик порожній.")
            return

        summary = self.build_summary()
        self.print_items(summary["items"])
        self.print_totals(summary)

    def checkout(self):
        print("\n=== Підсумок замовлення ===")

        if not self.cart:
            print("Оформлення недоступне: кошик порожній.")
            return None

        summary = self.build_summary()
        self.print_items(summary["items"])
        print(f"Кількість товарів: {summary['item_count']}")
        self.print_totals(summary)
        print("Це навчальний розрахунок. Оплата не проводиться.")
        return summary

    def show_menu(self):
        print("\n=== TechShop ===")
        print("1 — Переглянути каталог")
        print("2 — Додати товар до кошика")
        print("3 — Переглянути кошик")
        print("4 — Оформити замовлення")
        print("0 — Вийти")

    def add_product_from_input(self):
        code = input("Введіть код товару: ")
        quantity = input("Введіть кількість: ")

        try:
            self.add_to_cart(code, quantity)
        except ValueError as error:
            print(f"Помилка: {error}")
        else:
            print("Товар додано до кошика.")

    def run(self):
        handlers = {
            "1": self.show_catalog,
            "2": self.add_product_from_input,
            "3": self.show_cart,
            "4": self.checkout,
        }

        while True:
            self.show_menu()
            choice = input("Оберіть дію: ").strip()

            if choice == "0":
                print("Роботу завершено.")
                break

            handler = handlers.get(choice)
            if handler is None:
                print("Невідомий пункт меню")
            else:
                handler()


if __name__ == "__main__":
    TechShop().run()
