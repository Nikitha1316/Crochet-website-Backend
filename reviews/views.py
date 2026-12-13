
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny

from accounts.permissions import IsCustomerUser
from products.models import Product
from orders.models import Order
from .models import ProductReview
from .serializers import ProductReviewSerializer


class ProductReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductReviewSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsCustomerUser()]

        return [AllowAny()]

    def get_queryset(self):
        return ProductReview.objects.filter(
            product_id=self.kwargs["product_id"]
        ).select_related("user", "product")

    def perform_create(self, serializer):
        product = get_object_or_404(
            Product,
            id=self.kwargs["product_id"]
        )

        has_received_product = Order.objects.filter(
            user=self.request.user,
            status=Order.Status.DELIVERED,
            items__product=product
        ).exists()

        if not has_received_product:
            raise ValidationError(
                "You can review a product only after receiving it."
            )

        if ProductReview.objects.filter(
            user=self.request.user,
            product=product
        ).exists():
            raise ValidationError(
                "You have already reviewed this product."
            )

        try:
            with transaction.atomic():
                serializer.save(
                    user=self.request.user,
                    product=product
                )
        except IntegrityError:
            raise ValidationError(
                "You have already reviewed this product."
            )


class CustomerReviewDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = ProductReviewSerializer
    permission_classes = [IsCustomerUser]

    def get_queryset(self):
        return ProductReview.objects.filter(
            user=self.request.user
        ).select_related("user", "product")
