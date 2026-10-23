from datetime import date

from django.db import transaction
from django.db.models import F

from catalog.models import Book
from promos.models import PromoCode

from .models import Order, OrderItem


class OutOfStockError(Exception):
    """Товара на складе меньше, чем в корзине."""
    pass


class AgeRestrictedError(Exception):
    """Книгу 18+ нельзя купить без подтверждённого возраста."""
    pass


class PromoError(Exception):
    """Промокод не прошёл проверку."""
    pass


def is_adult(birth_date):
    if not birth_date:
        return False
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day)) >= 18


def validate_promo(promo, cart_total):
    """Проверяет промокод, возвращает сумму скидки. Бросает PromoError."""
    now = date.today()
    if not promo.is_active:
        raise PromoError("Промокод неактивен.")
    if not (promo.valid_from.date() <= now <= promo.valid_to.date()):
        raise PromoError("Срок действия промокода истёк.")
    if promo.used_count >= promo.usage_limit:
        raise PromoError("Лимит использований промокода исчерпан.")
    if cart_total < promo.min_order_amount:
        raise PromoError(f"Минимальная сумма заказа для этого промокода — {promo.min_order_amount} ₽.")

    if promo.discount_type == PromoCode.DiscountType.PERCENT:
        discount = cart_total * promo.value / 100
    else:
        discount = promo.value

    # Скидка не может быть больше суммы заказа
    return min(discount, cart_total)


@transaction.atomic
def place_order(user, order_form, cart_lines, promo=None):
    """Создаёт заказ, списывает остатки и применяет промокод в одной транзакции."""
    product_ids = [line.book.pk for line in cart_lines]
    books = Book.objects.select_for_update().in_bulk(product_ids)

    # Правило Д1: проверка 18+
    for line in cart_lines:
        book = books[line.book.pk]
        if book.age_rating == Book.AgeRating.EIGHTEEN and not is_adult(user.birth_date):
            raise AgeRestrictedError(
                f"Книгу «{book.title}» (18+) нельзя оформить без подтверждённой даты рождения (старше 18 лет)."
            )

    order = order_form.save(commit=False)
    order.user = user
    order.save()

    subtotal = 0
    for line in cart_lines:
        book = books[line.book.pk]
        if book.stock < line.quantity:
            raise OutOfStockError(
                f"Книги «{book.title}» на складе {book.stock} шт., а в корзине {line.quantity}."
            )
        OrderItem.objects.create(
            order=order,
            book=book,
            price=book.price,
            quantity=line.quantity,
        )
        subtotal += book.price * line.quantity
        Book.objects.filter(pk=book.pk).update(stock=F("stock") - line.quantity)

    # Применение промокода (М2)
    if promo:
        discount = validate_promo(promo, subtotal)
        order.promo = promo
        order.promo_code = promo.code
        order.discount_amount = discount
        order.save(update_fields=["promo", "promo_code", "discount_amount"])
        PromoCode.objects.filter(pk=promo.pk).update(used_count=F("used_count") + 1)

    return order


@transaction.atomic
def cancel_order(order):
    """Отменяет заказ и возвращает книги на склад."""
    for item in order.items.all():
        Book.objects.filter(pk=item.book_id).update(stock=F("stock") + item.quantity)
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status", "updated_at"])
# ��������� ���� ��� ����������
