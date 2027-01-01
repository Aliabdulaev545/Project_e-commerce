import json
from abc import ABC, abstractmethod
from typing import List


class BaseProduct(ABC):
    """Абстрактный базовый класс для всех продуктов."""

    name: str
    description: str
    quantity: int

    @property
    @abstractmethod
    def price(self) -> float:
        """Цена продукта."""
        ...

    @abstractmethod
    def __str__(self) -> str:
        """Строковое представление продукта."""
        ...

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"name={self.name!r}, description={self.description!r}, "
            f"price={self.price!r}, quantity={self.quantity!r})"
        )


class ReprMixin:
    def __init__(self, *args, **kwargs) -> None:
        print(f"Создан объект: {self!r}")
        super().__init__()


class Product(ReprMixin, BaseProduct):
    """Класс для описания товара в интернет-магазине."""

    name: str
    description: str
    __price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Товар с нулевым количеством не может быть добавлен")
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity
        super().__init__()

    def __str__(self) -> str:
        """Строковое отображение продукта."""
        return f"{self.name}, {self.price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: "Product") -> float:
        """Сложение только товаров одного класса."""
        if type(self) is not type(other):
            raise TypeError("Складывать можно только товары одного класса")
        return (self.price * self.quantity) + (other.price * other.quantity)

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        if new_price < self.__price:
            answer = input(f"Понизить цену с {self.__price} до {new_price}? (y/n): ")
            if answer.lower() != "y":
                return

        self.__price = new_price

    @classmethod
    def new_product(cls, product_data: dict, products_list: list | None = None) -> "Product":
        if products_list:
            for p in products_list:
                if p.name == product_data["name"]:
                    p.quantity += product_data["quantity"]
                    if product_data["price"] > p.price:
                        p.price = product_data["price"]
                    return p

        return cls(
            name=product_data["name"],
            description=product_data["description"],
            price=product_data["price"],
            quantity=product_data["quantity"],
        )


class Smartphone(Product):
    """Смартфон — наследник Product."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Трава газонная — наследник Product."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: str,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color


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

    def __str__(self) -> str:
        """Строковое отображение категории: общее количество товаров на складе."""
        total_quantity = sum(product.quantity for product in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    def average_price(self) -> float:
        """Средняя цена товаров в категории. 0, если товаров нет."""
        try:
            return sum(product.price for product in self.__products) / len(self.__products)
        except ZeroDivisionError:
            return 0

    def add_product(self, product: Product) -> None:
        """Добавляет продукт в категорию, только Product и его наследников."""
        if not isinstance(product, Product):
            raise TypeError("В категорию можно добавлять только Product и его наследников")
        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        """Геттер, возвращающий строку со всеми продуктами категории."""
        return "\n".join([str(product) for product in self.__products])


# (Дополнительное задание) Класс-итератор для перебора товаров категории
class CategoryIterator:
    """Итератор для перебора товаров в категории."""

    def __init__(self, category: Category):
        self._products = category._Category__products  # type: ignore[attr-defined]
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self) -> Product:
        if self._index < len(self._products):
            product = self._products[self._index]
            self._index += 1
            return product
        raise StopIteration


def load_data_from_json(file_path: str) -> List[Category]:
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
    # Демонстрация работы
    product1 = Product("Ноутбук", "Игровой ноутбук", 150000.50, 5)
    product2 = Product("Мышь", "Беспроводная мышь", 2500.00, 20)

    print(product1)  # Ноутбук, 150000.5 руб. Остаток: 5 шт.

    total_cost = product1 + product2
    print(f"Общая стоимость: {total_cost} руб.")

    category1 = Category("Электроника", "Техника и гаджеты", [product1, product2])
    print(category1)  # Электроника, количество продуктов: 25 шт.

    print("\nПеребор товаров через итератор:")
    iterator = CategoryIterator(category1)
    for p in iterator:
        print(p)
