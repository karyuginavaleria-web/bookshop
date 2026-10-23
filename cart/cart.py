from dataclasses import dataclass
from decimal import Decimal

from catalog.models import Book

CART_SESSION_KEY = "cart"


@dataclass
class CartLine:
    book: Book
    quantity: int

    @property
    def total(self):
        return self.book.price * self.quantity


class Cart:
    """Корзина покупателя. Хранится в сессии как {"id книги": количество}."""

    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(CART_SESSION_KEY, {})

    def get_quantity(self, book):
        return self.items.get(str(book.pk), 0)

    def add(self, book, quantity=1, replace=False):
        """Добавляет книгу, но не больше остатка. Возвращает итоговое количество."""
        key = str(book.pk)
        if not replace:
            quantity += self.get_quantity(book)
        quantity = min(quantity, book.stock)
        if quantity > 0:
            self.items[key] = quantity
        else:
            self.items.pop(key, None)
        self.save()
        return quantity

    def remove(self, book):
        self.items.pop(str(book.pk), None)
        self.save()

    def clear(self):
        self.items = {}
        self.save()

    def save(self):
        self.session[CART_SESSION_KEY] = self.items
        self.session.modified = True

    def lines(self):
        books = Book.objects.filter(pk__in=self.items.keys(), is_active=True)
        return [CartLine(book, self.items[str(book.pk)]) for book in books]

    def total_price(self):
        return sum((line.total for line in self.lines()), Decimal("0"))

    def __len__(self):
        return sum(self.items.values())
# ����� ������� ��� ������ � ��������
