from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.cart import Cart
from promos.models import PromoCode

from .forms import OrderForm
from .services import (
    AgeRestrictedError,
    OutOfStockError,
    PromoError,
    cancel_order,
    place_order,
    validate_promo,
)


@login_required
def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        messages.info(request, "Корзина пуста.")
        return redirect("cart:detail")

    # Считаем суммы
    subtotal = sum((line.total for line in lines), Decimal("0"))
    discount = Decimal("0")
    
    # Проверяем промокод из сессии
    promo = None
    promo_id = request.session.get("promo_id")
    if promo_id:
        promo = PromoCode.objects.filter(pk=promo_id).first()
        if promo:
            try:
                discount = validate_promo(promo, subtotal)
            except PromoError as e:
                messages.warning(request, f"Промокод больше не действует: {e}")
                del request.session["promo_id"]
                promo = None

    total = subtotal - discount

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            try:
                # Передаем promo в сервис оформления заказа
                order = place_order(request.user, form, lines, promo=promo)
            except (OutOfStockError, AgeRestrictedError, PromoError) as error:
                messages.error(request, str(error))
                return redirect("cart:detail")

            # Очищаем корзину и промокод только после успешного оформления
            cart.clear()
            if "promo_id" in request.session:
                del request.session["promo_id"]
            messages.success(request, f"Заказ №{order.pk} оформлен. Спасибо за покупку!")
            return redirect(order)
    else:
        user = request.user
        form = OrderForm(initial={"full_name": user.get_full_name() or user.username})

    context = {
        "form": form,
        "lines": lines,
        "subtotal": subtotal,
        "promo": promo,
        "discount": discount,
        "total": total,
    }
    return render(request, "orders/checkout.html", context)


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related("items__book")
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        request.user.orders.prefetch_related("items__book"), pk=pk
    )
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(request.user.orders, pk=pk)
    if order.can_be_cancelled:
        cancel_order(order)
        messages.success(request, f"Заказ №{order.pk} отменён, книги возвращены на склад.")
    else:
        messages.error(request, f"Заказ в статусе «{order.get_status_display()}» отменить нельзя.")
    return redirect(order)