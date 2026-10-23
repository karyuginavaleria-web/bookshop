from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Book

from .cart import Cart
from .forms import CartAddForm


@require_POST
def cart_add(request, book_id):
    book = get_object_or_404(Book, pk=book_id, is_active=True)
    form = CartAddForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Укажите количество от 1 до 99.")
        return redirect(book)

    cart = Cart(request)
    quantity = form.cleaned_data["quantity"]
    replace = form.cleaned_data["replace"]
    requested = quantity if replace else cart.get_quantity(book) + quantity
    in_cart = cart.add(book, quantity, replace=replace)

    if in_cart == 0:
        messages.error(request, f"Книги «{book.title}» нет в наличии.")
    elif in_cart < requested:
        messages.warning(
            request, f"На складе только {book.stock} шт. книги «{book.title}»."
        )
    else:
        messages.success(request, f"«{book.title}»: в корзине {in_cart} шт.")
    return redirect("cart:detail")


@require_POST
def cart_remove(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    Cart(request).remove(book)
    messages.info(request, f"«{book.title}» удалена из корзины.")
    return redirect("cart:detail")


def cart_detail(request):
    cart = Cart(request)
    lines = cart.lines()
    
    total = cart.total_price()
    promo = None
    discount = 0
    
    promo_id = request.session.get("promo_id")
    if promo_id:
        promo = PromoCode.objects.filter(pk=promo_id).first()
        if promo:
            try:
                discount = validate_promo(promo, total)
            except PromoError as e:
                messages.warning(request, f"Промокод больше не действует: {e}")
                del request.session["promo_id"]
                promo = None

    context = {
        "lines": lines,
        "subtotal": total,
        "promo": promo,
        "discount": discount,
        "total": total - discount,
    }
    return render(request, "cart/detail.html", context)
from promos.models import PromoCode
from promos.forms import PromoApplyForm
from django.views.decorators.http import require_POST
from orders.services import validate_promo, PromoError  # импортируй, если еще нет

@require_POST
def promo_apply(request):
    form = PromoApplyForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Введите промокод.")
        return redirect("cart:detail")

    code = form.cleaned_data["code"].strip()
    promo = PromoCode.objects.filter(code__iexact=code).first()
    
    if not promo:
        messages.error(request, "Промокод не найден.")
        return redirect("cart:detail")

    cart = Cart(request)
    try:
        # Проверяем, подходит ли промокод под текущую корзину
        validate_promo(promo, cart.total_price())
        request.session["promo_id"] = promo.pk
        messages.success(request, f"Промокод «{promo.code}» применён.")
    except PromoError as e:
        messages.error(request, str(e))

    return redirect("cart:detail")


@require_POST
def promo_remove(request):
    if "promo_id" in request.session:
        del request.session["promo_id"]
        messages.info(request, "Промокод удалён.")
    return redirect("cart:detail")
# ��������� ���������� � �������� �������
