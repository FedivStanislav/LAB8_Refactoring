from decimal import Decimal, ROUND_HALF_UP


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

    def show_cart(self):
        print("\n=== Кошик ===")

        if not self.cart:
            print("Кошик порожній.")
            return

        subtotal = Decimal("0.00")

        for code, quantity in self.cart.items():
            product = self.catalog[code]
            line_total = product["price"] * quantity
            subtotal += line_total

            print(
                f"{product['name']}: {quantity} шт. × "
                f"{product['price']:.2f} грн = {line_total:.2f} грн"
            )

        discount_rate, discount, after_discount, delivery, total = (
            self.calculate_totals(subtotal)
        )

        print(f"Сума товарів: {subtotal:.2f} грн")
        print(f"Знижка ({discount_rate * 100:.0f}%): {discount:.2f} грн")
        print(f"Після знижки: {after_discount:.2f} грн")
        print(f"Доставка: {delivery:.2f} грн")
        print(f"До сплати: {total:.2f} грн")

    def checkout(self):
        print("\n=== Підсумок замовлення ===")

        if not self.cart:
            print("Оформлення недоступне: кошик порожній.")
            return None

        subtotal = Decimal("0.00")
        item_count = 0
        lines = []

        for code, quantity in self.cart.items():
            product = self.catalog[code]
            line_total = product["price"] * quantity

            lines.append(
                {
                    "code": code,
                    "name": product["name"],
                    "quantity": quantity,
                    "price": product["price"],
                    "line_total": line_total,
                }
            )

            subtotal += line_total
            item_count += quantity

        discount_rate, discount, after_discount, delivery, total = (
            self.calculate_totals(subtotal)
        )

        for line in lines:
            print(
                f"{line['name']}: {line['quantity']} шт. × "
                f"{line['price']:.2f} грн = {line['line_total']:.2f} грн"
            )

        print(f"Кількість товарів: {item_count}")
        print(f"Сума товарів: {subtotal:.2f} грн")
        print(f"Знижка ({discount_rate * 100:.0f}%): {discount:.2f} грн")
        print(f"Після знижки: {after_discount:.2f} грн")
        print(f"Доставка: {delivery:.2f} грн")
        print(f"До сплати: {total:.2f} грн")
        print("Це навчальний розрахунок. Оплата не проводиться.")

        return {
            "items": lines,
            "item_count": item_count,
            "subtotal": subtotal,
            "discount_rate": discount_rate,
            "discount": discount,
            "after_discount": after_discount,
            "delivery": delivery,
            "total": total,
        }

    def run(self):
        while True:
            print("\n=== TechShop ===")
            print("1 — Переглянути каталог")
            print("2 — Додати товар до кошика")
            print("3 — Переглянути кошик")
            print("4 — Оформити замовлення")
            print("0 — Вийти")

            choice = input("Оберіть дію: ").strip()

            if choice == "1":
                self.show_catalog()
            elif choice == "2":
                code = input("Введіть код товару: ")
                quantity = input("Введіть кількість: ")

                try:
                    self.add_to_cart(code, quantity)
                except ValueError as error:
                    print(f"Помилка: {error}")
                else:
                    print("Товар додано до кошика.")
            elif choice == "3":
                self.show_cart()
            elif choice == "4":
                self.checkout()
            elif choice == "0":
                print("Роботу завершено.")
                break
            else:
                print("Невідомий пункт меню")


if __name__ == "__main__":
    TechShop().run()
