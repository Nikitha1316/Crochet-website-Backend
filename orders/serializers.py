
from decimal import Decimal

from rest_framework import serializers

from .models import Cart, CartItem, Order, OrderItem


class CartItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    product_price = serializers.DecimalField(
        source="product.price",
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    product_image = serializers.ImageField(
        source="product.image",
        read_only=True
    )

    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem

        fields = [
            "id",
            "product",
            "product_name",
            "product_price",
            "product_image",
            "quantity",
            "subtotal",
            "added_at",
        ]

        read_only_fields = [
            "id",
            "product_name",
            "product_price",
            "product_image",
            "subtotal",
            "added_at",
        ]

    def get_subtotal(self, obj):
        return obj.product.price * obj.quantity

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Quantity must be at least 1."
            )

        return value

    def validate_product(self, value):
        if not value.is_active or not value.category.is_active:
            raise serializers.ValidationError(
                "This product is currently unavailable."
            )

        if not value.is_in_stock:
            raise serializers.ValidationError(
                "This product is out of stock."
            )

        return value


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart

        fields = [
            "id",
            "items",
            "total_amount",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields

    def get_total_amount(self, obj):
        return sum(
            (
                item.product.price * item.quantity
                for item in obj.items.all()
            ),
            start=Decimal("0.00")
        )


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem

        fields = [
            "id",
            "product",
            "product_name",
            "price",
            "quantity",
        ]

        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order

        fields = [
            "id",
            "order_number",
            "total_amount",
            "status",
            "shipping_address",
            "items",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields
