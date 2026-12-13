
import uuid
from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from products.permissions import IsAdminUserRole

from .models import Cart, CartItem, Order, OrderItem
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    OrderSerializer,
)


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = CartSerializer(cart)

        return Response(serializer.data)


class AddToCartView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        product_id = request.data.get("product")
        quantity = request.data.get("quantity", 1)

        if not product_id:
            return Response(
                {"error": "Product ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if isinstance(quantity, bool):
                raise ValueError

            quantity = int(quantity)
        except (TypeError, ValueError):
            return Response(
                {"error": "Quantity must be a valid integer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if quantity < 1:
            return Response(
                {"error": "Quantity must be at least 1."},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = get_object_or_404(
            Product.objects.select_for_update().select_related(
                "category"
            ),
            id=product_id,
            is_active=True,
            category__is_active=True
        )

        if not product.is_in_stock:
            return Response(
                {"error": "Product is out of stock."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart = Cart.objects.select_for_update().get(
            pk=cart.pk
        )

        cart_item = CartItem.objects.filter(
            cart=cart,
            product=product
        ).first()

        if cart_item:
            cart_item = CartItem.objects.select_for_update().get(
                pk=cart_item.pk
            )
            new_quantity = cart_item.quantity + quantity
        else:
            new_quantity = quantity

        if (
            not product.is_made_to_order
            and new_quantity > product.stock_quantity
        ):
            return Response(
                {"error": "Requested quantity exceeds available stock."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item, item_created = CartItem.objects.update_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": new_quantity}
        )

        return Response(
            {
                "message": "Product added to cart.",
                "item": CartItemSerializer(cart_item).data
            },
            status=(
                status.HTTP_201_CREATED
                if item_created
                else status.HTTP_200_OK
            )
        )


class UpdateCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def patch(self, request, item_id):
        cart = get_object_or_404(
            Cart.objects.select_for_update(),
            user=request.user
        )

        cart_item = get_object_or_404(
            CartItem.objects.select_for_update().select_related(
                "product",
                "product__category"
            ),
            id=item_id,
            cart=cart
        )

        quantity = request.data.get("quantity")

        try:
            if isinstance(quantity, bool):
                raise ValueError

            quantity = int(quantity)
        except (TypeError, ValueError):
            return Response(
                {"error": "A valid quantity is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if quantity < 1:
            return Response(
                {"error": "Quantity must be at least 1."},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = Product.objects.select_for_update().select_related(
            "category"
        ).get(pk=cart_item.product_id)

        if (
            not product.is_active
            or not product.category.is_active
            or not product.is_in_stock
        ):
            return Response(
                {"error": "This product is currently unavailable."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if (
            not product.is_made_to_order
            and quantity > product.stock_quantity
        ):
            return Response(
                {"error": "Requested quantity exceeds available stock."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = quantity
        cart_item.save(update_fields=["quantity"])

        return Response(
            {
                "message": "Cart quantity updated.",
                "item": CartItemSerializer(cart_item).data
            }
        )


class RemoveCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def delete(self, request, item_id):
        cart = get_object_or_404(
            Cart.objects.select_for_update(),
            user=request.user
        )

        cart_item = get_object_or_404(
            CartItem.objects.select_for_update(),
            id=item_id,
            cart=cart
        )

        cart_item.delete()

        return Response(
            {"message": "Product removed from cart."},
            status=status.HTTP_200_OK
        )


class PlaceOrderView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        shipping_address = request.data.get("shipping_address")

        if (
            not isinstance(shipping_address, str)
            or not shipping_address.strip()
        ):
            return Response(
                {"error": "A valid shipping address is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart = Cart.objects.select_for_update().get(
            pk=cart.pk
        )

        cart_items = list(
            CartItem.objects.select_for_update().filter(
                cart=cart
            ).order_by("pk")
        )

        if not cart_items:
            return Response(
                {"error": "Your cart is empty."},
                status=status.HTTP_400_BAD_REQUEST
            )

        product_ids = [
            item.product_id for item in cart_items
        ]

        products = list(
            Product.objects.select_for_update().select_related(
                "category"
            ).filter(
                pk__in=product_ids
            ).order_by("pk")
        )

        product_map = {
            product.pk: product for product in products
        }

        total_amount = Decimal("0.00")

        for item in cart_items:
            product = product_map.get(item.product_id)

            if product is None:
                return Response(
                    {"error": "A product in your cart no longer exists."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if (
                not product.is_active
                or not product.category.is_active
                or not product.is_in_stock
            ):
                return Response(
                    {"error": f"{product.name} is unavailable."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if (
                not product.is_made_to_order
                and item.quantity > product.stock_quantity
            ):
                return Response(
                    {
                        "error": (
                            f"Insufficient stock for {product.name}."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            total_amount += product.price * item.quantity

        order = Order.objects.create(
            user=request.user,
            order_number=f"CR-{uuid.uuid4().hex[:12].upper()}",
            total_amount=total_amount,
            shipping_address=shipping_address.strip()
        )

        for item in cart_items:
            product = product_map[item.product_id]

            if not product.is_made_to_order:
                product.stock_quantity -= item.quantity
                product.save(update_fields=["stock_quantity"])

            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                price=product.price,
                quantity=item.quantity
            )

        CartItem.objects.filter(
            pk__in=[item.pk for item in cart_items]
        ).delete()

        order = Order.objects.prefetch_related("items").get(
            pk=order.pk
        )

        return Response(
            {
                "message": "Order placed successfully.",
                "order": OrderSerializer(order).data
            },
            status=status.HTTP_201_CREATED
        )


class CustomerOrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")


class CustomerOrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")


class AdminOrderListView(generics.ListAPIView):
    permission_classes = [IsAdminUserRole]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.select_related(
            "user"
        ).prefetch_related("items")


class AdminOrderStatusUpdateView(APIView):
    permission_classes = [IsAdminUserRole]

    STATUS_TRANSITIONS = {
        Order.Status.PENDING: [
            Order.Status.CONFIRMED,
            Order.Status.CANCELLED,
        ],
        Order.Status.CONFIRMED: [
            Order.Status.PROCESSING,
            Order.Status.CANCELLED,
        ],
        Order.Status.PROCESSING: [
            Order.Status.SHIPPED,
            Order.Status.CANCELLED,
        ],
        Order.Status.SHIPPED: [
            Order.Status.DELIVERED,
        ],
        Order.Status.DELIVERED: [],
        Order.Status.CANCELLED: [],
    }

    @transaction.atomic
    def patch(self, request, order_id):
        order = get_object_or_404(
            Order.objects.select_for_update(),
            pk=order_id
        )

        new_status = request.data.get("status")

        if new_status not in Order.Status.values:
            return Response(
                {"error": "Invalid order status."},
                status=status.HTTP_400_BAD_REQUEST
            )

        allowed_statuses = self.STATUS_TRANSITIONS.get(
            order.status,
            []
        )

        if new_status not in allowed_statuses:
            return Response(
                {
                    "error": (
                        f"Cannot change order status from "
                        f"{order.status} to {new_status}."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status == Order.Status.CANCELLED:
            order_items = list(
                order.items.select_related("product").all()
            )

            quantities_by_product = {}

            for item in order_items:
                quantities_by_product[item.product_id] = (
                    quantities_by_product.get(item.product_id, 0)
                    + item.quantity
                )

            products = Product.objects.select_for_update().filter(
                pk__in=quantities_by_product.keys()
            ).order_by("pk")

            for product in products:
                if not product.is_made_to_order:
                    product.stock_quantity += (
                        quantities_by_product[product.pk]
                    )

                    product.save(
                        update_fields=["stock_quantity"]
                    )

        order.status = new_status
        order.save(update_fields=["status", "updated_at"])

        order = Order.objects.prefetch_related("items").get(
            pk=order.pk
        )

        return Response(
            {
                "message": "Order status updated successfully.",
                "order": OrderSerializer(order).data
            },
            status=status.HTTP_200_OK
        )
