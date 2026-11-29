import json
from typing import List


class Product:
    """Класс для описания товара в интернет-магазине."""

    name: str
    description: str
    __price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    @property
    def price(self) -> float:
        """Геттер для цены."""
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        """Сеттер для цены с проверкой на положительное значение и подтверждением понижения."""
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        # Если новая цена ниже текущей, спрашиваем подтверждение
        if new_price < self.__price:
            answer = input(f"Понизить цену с {self.__price} до {new_price}? (y/n): ")
            if answer.lower() != "y":
                return  # Отмена действия

        self.__price = new_price

    @classmethod
    def new_product(cls, product_data: dict, products_list: list = None) -> "Product":
        """Класс-метод для создания товара из словаря с проверкой на дубликаты."""
        if products_list:
            for p in products_list:
                if p.name == product_data["name"]:
                    # Если нашли дубликат: складываем количество
                    p.quantity += product_data["quantity"]
                    # Выбираем максимальную цену
                    if product_data["price"] > p.price:
                        p.price = product_data["price"]
                    return p  # Возвращаем существующий обновленный товар

        # Если дубликата нет — создаем новый
        return cls(
            name=product_data["name"],
            description=product_data["description"],
            price=product_data["price"],
            quantity=product_data["quantity"],
        )


class Category:
    """Класс для описания категории товаров."""

    name: str
    description: str
    __products: List[Product]

    category_count: int = 0
    product_count: int = 0

    def __init__(self, name: str, description: str, products: List[Product]) -> None:
        self.name = name
        self.description = description
        self.__products = products

        Category.category_count += 1
        Category.product_count += len(products)

    def add_product(self, product: Product) -> None:
        """Добавляет продукт в категорию."""
        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        """Геттер, возвращающий строку со всеми продуктами категории."""
        result = ""
        for product in self.__products:
            result += f"{product.name}, {product.price} руб. Остаток: {product.quantity} шт.\n"
        return result


def load_data_from_json(file_path: str) -> List[Category]:
    """Загружает категории и товары из JSON-файла."""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    categories: List[Category] = []
    for category_data in data:
        products = [
            Product(
                name=p["name"],
                description=p["description"],
                price=p["price"],
                quantity=p["quantity"],
            )
            for p in category_data.get("products", [])
        ]
        categories.append(
            Category(
                name=category_data["name"],
                description=category_data["description"],
                products=products,
            )
        )
    return categories


if __name__ == "__main__":
    product1 = Product("Ноутбук", "Игровой ноутбук", 150000.50, 5)
    product2 = Product("Мышь", "Беспроводная мышь", 2500.00, 20)

    category1 = Category("Электроника", "Техника и гаджеты", [product1])
    category1.add_product(product2)

    print(f"Категорий: {Category.category_count}")
    print(f"Товаров: {Category.product_count}")
    print(category1.products)
