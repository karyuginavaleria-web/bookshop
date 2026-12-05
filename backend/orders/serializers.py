from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "book", "book_title", "price", "quantity", "total"]
        read_only_fields = fields

    total = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    subtotal = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "full_name",
            "phone",
            "address",
            "comment",
            "promo_code",
            "discount_amount",
            "subtotal",
            "total_price",
            "created_at",
            "items",
        ]
        read_only_fields = fields


class OrderCreateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=30)
    address = serializers.CharField(max_length=300)
    comment = serializers.CharField(required=False, allow_blank=True)