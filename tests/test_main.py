import json

import pytest

from src.main import Category, CategoryIterator, Product, load_data_from_json


@pytest.fixture(autouse=True)
def reset_class_counters():
    """Сбрасывает атрибуты класса Category перед каждым тестом для изоляции."""
    Category.category_count = 0
    Category.product_count = 0
    yield


@pytest.fixture
def product():
    return Product(
        name="Тестовый товар",
        description="Описание товара",
        price=1999.99,
        quantity=10,
    )


@pytest.fixture
def category(product):
    return Category(
        name="Тестовая категория",
        description="Описание категории",
        products=[product],
    )


# --- Тесты инициализации Product ---


def test_product_init(product):
    assert product.name == "Тестовый товар"
    assert product.description == "Описание товара"
    assert product.price == 1999.99
    assert product.quantity == 10


def test_product_types(product):
    assert isinstance(product.name, str)
    assert isinstance(product.description, str)
    assert isinstance(product.price, float)
    assert isinstance(product.quantity, int)


# --- Тесты инициализации Category ---


def test_category_init(category, product):
    assert category.name == "Тестовая категория"
    assert category.description == "Описание категории"
    assert category.products == "Тестовый товар, 1999.99 руб. Остаток: 10 шт."


# --- Тесты подсчёта товаров ---


def test_product_count_single_category(product):
    Category("Категория 1", "Описание", [product])
    assert Category.product_count == 1


def test_product_count_multiple_categories(product):
    product2 = Product("Товар 2", "Описание", 500.00, 3)
    Category("Категория 1", "Описание", [product])
    Category("Категория 2", "Описание", [product2, product])
    assert Category.product_count == 3


def test_product_count_empty_category():
    Category("Пустая категория", "Описание", [])
    assert Category.product_count == 0


# --- Тесты подсчёта категорий ---


def test_category_count_zero():
    assert Category.category_count == 0


def test_category_count_increments(product):
    Category("Категория 1", "Описание", [product])
    assert Category.category_count == 1

    Category("Категория 2", "Описание", [])
    assert Category.category_count == 2


def test_category_count_multiple_with_products(product):
    Category("Категория 1", "Описание", [product])
    Category("Категория 2", "Описание", [product])
    Category("Категория 3", "Описание", [])
    assert Category.category_count == 3
    assert Category.product_count == 2


# --- Тест загрузки из JSON ---


def test_load_data_from_json(tmp_path):
    data = [
        {
            "name": "Категория",
            "description": "Описание",
            "products": [
                {
                    "name": "Товар",
                    "description": "Описание",
                    "price": 100.0,
                    "quantity": 5,
                }
            ],
        }
    ]
    file = tmp_path / "products.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    categories = load_data_from_json(str(file))
    assert len(categories) == 1
    assert categories[0].name == "Категория"
    assert "Товар, 100.0 руб. Остаток: 5 шт." in categories[0].products


# --- НОВЫЕ ТЕСТЫ ДЛЯ ДЗ 14.2 ---


def test_category_add_product(category):
    """Тест добавления продукта в категорию и обновления счетчиков."""
    new_product = Product("Новый товар", "Описание", 100.0, 5)
    initial_count = Category.product_count

    category.add_product(new_product)

    assert Category.product_count == initial_count + 1
    assert "Новый товар, 100.0 руб. Остаток: 5 шт." in category.products


def test_product_price_setter_valid(product):
    """Тест успешного изменения цены (положительное значение, цена растет)."""
    product.price = 5000.50
    assert product.price == 5000.50


def test_product_price_setter_invalid(product, capsys):
    """Тест проверки цены на положительное значение."""
    product.price = -10.0
    assert product.price == 1999.99  # Цена не изменилась

    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out

    product.price = 0
    assert product.price == 1999.99


def test_new_product_classmethod_no_duplicates():
    """Тест класс-метода new_product, если дубликатов нет."""
    data = {
        "name": "Смартфон",
        "description": "Хороший смартфон",
        "price": 50000.0,
        "quantity": 5,
    }
    product = Product.new_product(data, products_list=[])

    assert isinstance(product, Product)
    assert product.name == "Смартфон"
    assert product.price == 50000.0
    assert product.quantity == 5


# --- ТЕСТЫ ДЛЯ ДОП. ЗАДАНИЙ ---


def test_new_product_classmethod_with_duplicate_lower_price(product):
    """Тест new_product: товар-дубликат с меньшей ценой (цена не меняется, количество суммируется)."""
    data = {
        "name": "Тестовый товар",  # совпадает с фикстурой product
        "description": "Другое описание",
        "price": 1000.0,  # Меньше, чем 1999.99
        "quantity": 5,
    }
    # Передаем список с существующим товаром
    result = Product.new_product(data, products_list=[product])

    assert result is product  # Вернулся тот же объект
    assert result.quantity == 15  # 10 + 5
    assert result.price == 1999.99  # Цена осталась старой (она выше)


def test_new_product_classmethod_with_duplicate_higher_price(product):
    """Тест new_product: товар-дубликат с большей ценой (цена обновляется, количество суммируется)."""
    data = {
        "name": "Тестовый товар",
        "description": "Другое описание",
        "price": 5000.0,  # Больше, чем 1999.99
        "quantity": 5,
    }
    result = Product.new_product(data, products_list=[product])

    assert result is product
    assert result.quantity == 15
    assert result.price == 5000.0  # Цена обновилась на большую


def test_product_price_setter_decrease_confirm_yes(product, monkeypatch, capsys):
    """Тест понижения цены с подтверждением 'y'."""

    def fake_input(prompt):
        print(prompt, end="")  # Эмулируем вывод приглашения в консоль
        return "y"

    # Имитируем ввод пользователя 'y'
    monkeypatch.setattr("builtins.input", fake_input)

    product.price = 1000.0
    assert product.price == 1000.0  # Цена понизилась

    # Проверяем, что программа запросила подтверждение
    captured = capsys.readouterr()
    assert "Понизить цену с 1999.99 до 1000.0? (y/n):" in captured.out


def test_product_price_setter_decrease_confirm_no(product, monkeypatch):
    """Тест понижения цены с отменой 'n'."""
    # Имитируем ввод пользователя 'n' (или любой другой)
    monkeypatch.setattr("builtins.input", lambda _: "n")

    product.price = 1000.0
    assert product.price == 1999.99  # Цена НЕ понизилась


# --- ТЕСТЫ ДЛЯ ДЗ 15.1 ---


def test_product_str():
    """Тест строкового отображения продукта."""
    product = Product("Смартфон", "Хороший", 1000.0, 5)
    assert str(product) == "Смартфон, 1000.0 руб. Остаток: 5 шт."


def test_category_str(product):
    """Тест строкового отображения категории (сумма всех quantity)."""
    product2 = Product("Товар 2", "Описание", 500.0, 3)
    category = Category("Тестовая категория", "Описание", [product, product2])
    # У фикстуры product quantity=10, у product2 quantity=3 => 13
    assert str(category) == "Тестовая категория, количество продуктов: 13 шт."


def test_product_add():
    """Тест магического метода сложения (общая стоимость товаров)."""
    product1 = Product("Товар 1", "Описание", 100.0, 10)  # 100 * 10 = 1000
    product2 = Product("Товар 2", "Описание", 200.0, 2)  # 200 * 2 = 400
    assert product1 + product2 == 1400.0


def test_product_add_type_error():
    """Тест ошибки при сложении продукта с чем-то другим."""
    product = Product("Товар 1", "Описание", 100.0, 10)
    with pytest.raises(TypeError):
        _ = product + 100


def test_category_iterator(category, product):
    """Тест итератора для категории (доп. задание)."""
    product2 = Product("Новый товар", "Описание", 100.0, 5)
    category.add_product(product2)

    products_from_iter = []
    for p in CategoryIterator(category):
        products_from_iter.append(p)

    assert len(products_from_iter) == 2
    assert products_from_iter[0] is product
    assert products_from_iter[1] is product2
