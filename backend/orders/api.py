
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Book
from promos.models import PromoCode

from .forms import OrderForm
from .models import Order
from .serializers import OrderSerializer, OrderCreateSerializer
from .services import (
    AgeRestrictedError,
    OutOfStockError,
    PromoError,
    cancel_order,
    place_order,
)


class OrderListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = request.user.orders.prefetch_related("items__book")
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        items = request.data.get("items", [])

        if not items:
            return Response(
                {"error": "Корзина пуста."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_lines = []
        for item in items:
            book_id = item.get("productId")
            quantity = item.get("quantity")

            try:
                book = Book.objects.get(pk=book_id)
                quantity = int(quantity)
            except (Book.DoesNotExist, TypeError, ValueError):
                return Response(
                    {"error": "Некорректная книга или количество."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if quantity < 1:
                return Response(
                    {"error": "Количество должно быть больше нуля."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            cart_lines.append(type("CartLine", (), {
                "book": book,
                "quantity": quantity
            })())

        form = OrderForm(data=serializer.validated_data)

        if not form.is_valid():
            return Response(form.errors, status=status.HTTP_400_BAD_REQUEST)

        promo = None
        promo_code = request.data.get("customer", {}).get("promo", "").strip()

        if promo_code:
            promo = PromoCode.objects.filter(
                code__iexact=promo_code
            ).first()

            if not promo:
                return Response(
                    {"error": "Промокод не найден."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        try:
            order = place_order(
                request.user,
                form,
                cart_lines,
                promo=promo
            )
        except (AgeRestrictedError, OutOfStockError, PromoError) as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED
        )


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        order = get_object_or_404(
            request.user.orders.prefetch_related("items__book"),
            pk=pk
        )
        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(request.user.orders, pk=pk)

        if not order.can_be_cancelled:
            return Response(
                {
                    "error": (
                        f"Заказ в статусе «{order.get_status_display()}» "
                        "отменить нельзя."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cancel_order(order)

        return Response(
            {
                "message": f"Заказ №{order.pk} отменён.",
                "status": order.status
            },
            status=status.HTTP_200_OK
        )
