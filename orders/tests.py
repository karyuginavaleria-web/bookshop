from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from catalog.models import Book, Genre, Publisher
from promos.models import PromoCode

from .models import Order, OrderItem

ORDER_DATA = {
    "full_name": "Анна Смирнова",
    "phone": "+7 913 000-00-00",
    "address": "Новосибирск, ул. Ленина, 1",
}


class CheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Справочники
        cls.genre = Genre.objects.create(name="Фантастика")
        cls.publisher = Publisher.objects.create(name="АСТ")

        # Обычная книга
        cls.book = Book.objects.create(
            title="Марсианские хроники",
            genre=cls.genre,
            publisher=cls.publisher,
            year=1950,
            price=Decimal("1000"),
            stock=5,
            age_rating=Book.AgeRating.TWELVE,
        )

        # Книга 18+
        cls.adult_book = Book.objects.create(
            title="1984",
            genre=cls.genre,
            publisher=cls.publisher,
            year=1949,
            price=Decimal("500"),
            stock=2,
            age_rating=Book.AgeRating.EIGHTEEN,
        )

        # Пользователи
        cls.adult = User.objects.create_user(
            username="adult", password="password123", birth_date=date(1990, 1, 1)
        )
        cls.teen = User.objects.create_user(
            username="teen", password="password123", birth_date=date(2010, 1, 1)
        )
        cls.other = User.objects.create_user(
            username="other", password="password123", birth_date=date(1990, 1, 1)
        )

        # Промокод
        cls.promo = PromoCode.objects.create(
            code="SALE10",
            discount_type=PromoCode.DiscountType.PERCENT,
            value=Decimal("10"),
            valid_from=timezone.now() - timedelta(days=1),
            valid_to=timezone.now() + timedelta(days=1),
            usage_limit=10,
            min_order_amount=Decimal("500"),
        )

    def add_to_cart(self, book, quantity=1):
        return self.client.post(reverse("cart:add", args=[book.pk]), {"quantity": quantity})

    def test_checkout_requires_login(self):
        self.add_to_cart(self.book)
        response = self.client.get(reverse("orders:checkout"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('orders:checkout')}"
        )

    def test_checkout_creates_order_and_decreases_stock(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.book, 2)
        response = self.client.post(reverse("orders:checkout"), ORDER_DATA)

        order = Order.objects.get(user=self.adult)
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual(order.total_price, Decimal("2000"))
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 3)
        self.assertEqual(self.client.session["cart"], {})

    def test_order_keeps_price_at_purchase_time(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.book, 1)
        self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        # Меняем цену книги
        Book.objects.filter(pk=self.book.pk).update(price=Decimal("1500"))
        order = Order.objects.get(user=self.adult)
        self.assertEqual(order.items.first().price, Decimal("1000"))  # Цена зафиксирована

    def test_out_of_stock_rolls_back_everything(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.book, 4)
        # Кто-то купил книгу параллельно, остаток стал 2
        Book.objects.filter(pk=self.book.pk).update(stock=2)
        
        response = self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        self.assertRedirects(response, reverse("cart:detail"))
        self.assertFalse(Order.objects.exists())  # Заказ не создался
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 2)  # Остаток не изменился

    def test_age_restriction_blocks_18_plus_for_teen(self):
        self.client.force_login(self.teen)
        self.add_to_cart(self.adult_book)
        response = self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        self.assertRedirects(response, reverse("cart:detail"))
        self.assertFalse(Order.objects.exists())

    def test_age_restriction_blocks_18_plus_without_birth_date(self):
        # Убираем дату рождения
        self.adult.birth_date = None
        self.adult.save()
        
        self.client.force_login(self.adult)
        self.add_to_cart(self.adult_book)
        self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        self.assertFalse(Order.objects.exists())

    def test_age_restriction_allows_adult(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.adult_book)
        self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        self.assertTrue(Order.objects.exists())

    def test_promo_code_applies_and_increments_usage(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.book, 1)  # Сумма 1000
        
        # Применяем промокод (эмулируем сохранение в сессию)
        session = self.client.session
        session["promo_id"] = self.promo.pk
        session.save()

        self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        order = Order.objects.get(user=self.adult)
        self.assertEqual(order.discount_amount, Decimal("100"))  # 10% от 1000
        self.assertEqual(order.total_price, Decimal("900"))
        self.assertEqual(order.promo_code, "SALE10")
        
        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 1)  # Счетчик увеличился

    def test_foreign_order_is_not_visible(self):
        order = Order.objects.create(user=self.adult, **ORDER_DATA)
        self.client.force_login(self.other)
        response = self.client.get(order.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_cancel_returns_stock(self):
        self.client.force_login(self.adult)
        self.add_to_cart(self.book, 2)
        self.client.post(reverse("orders:checkout"), ORDER_DATA)
        
        order = Order.objects.get(user=self.adult)
        self.client.post(reverse("orders:cancel", args=[order.pk]))
        
        order.refresh_from_db()
        self.book.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)
        self.assertEqual(self.book.stock, 5)  # Вернулось 2 книги
# ����� ��� �������� ���������� � ����
