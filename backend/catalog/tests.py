from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Author, Book, Genre, Publisher


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.genre = Genre.objects.create(name="Классика")
        cls.other_genre = Genre.objects.create(name="Фантастика")
        cls.author = Author.objects.create(name="Лев Толстой")
        cls.publisher = Publisher.objects.create(name="АСТ")

        cls.book = Book.objects.create(
            title="Война и мир",
            genre=cls.genre,
            publisher=cls.publisher,
            year=1869,
            price=Decimal("1000"),
            stock=5,
        )
        cls.book.authors.add(cls.author)

        cls.other = Book.objects.create(
            title="Марсианские хроники",
            genre=cls.other_genre,
            publisher=cls.publisher,
            year=1950,
            price=Decimal("500"),
            stock=0,
        )

        cls.hidden = Book.objects.create(
            title="Скрытая книга",
            genre=cls.genre,
            publisher=cls.publisher,
            year=2000,
            price=Decimal("300"),
            stock=3,
            is_active=False,
        )

    def test_inactive_book_is_hidden(self):
        response = self.client.get(reverse("catalog:book_list"))
        self.assertContains(response, self.book.title)
        self.assertNotContains(response, self.hidden.title)

        response = self.client.get(self.hidden.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_filter_by_genre(self):
        response = self.client.get(self.genre.get_absolute_url())
        self.assertContains(response, self.book.title)
        self.assertNotContains(response, self.other.title)

    def test_search_ignores_case_for_cyrillic(self):
        response = self.client.get(reverse("catalog:book_list"), {"q": "ВОЙНА"})
        self.assertContains(response, self.book.title)
        self.assertNotContains(response, self.other.title)

    def test_book_detail_shows_price_and_stock(self):
        response = self.client.get(self.book.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["book"].price, Decimal("1000"))
        self.assertContains(response, "В наличии")

    def test_pagination(self):
        for i in range(10):
            Book.objects.create(
                title=f"Книга {i}",
                genre=self.genre,
                publisher=self.publisher,
                year=2000,
                price=Decimal("100"),
                stock=1,
            )
        # активных книг всего 12 (book + other + 10)
        response = self.client.get(reverse("catalog:book_list"), {"page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page"].number, 2)
        self.assertEqual(len(response.context["page"].object_list), 4)