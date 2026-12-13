
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from .models import Wishlist, WishlistItem
from .serializers import WishlistSerializer


class WishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlist, _ = Wishlist.objects.get_or_create(
            user=request.user
        )

        wishlist = Wishlist.objects.prefetch_related(
            "items__product"
        ).get(pk=wishlist.pk)

        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data)


class AddToWishlistView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        product_id = request.data.get("product_id")

        try:
            product_id = serializers.IntegerField(
                min_value=1
            ).run_validation(product_id)
        except serializers.ValidationError:
            return Response(
                {"error": "A valid positive product ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = get_object_or_404(
            Product.objects.select_related("category"),
            id=product_id,
            is_active=True,
            category__is_active=True
        )

        wishlist, _ = Wishlist.objects.get_or_create(
            user=request.user
        )

        _, item_created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product
        )

        if not item_created:
            return Response(
                {"message": "Product is already in your wishlist."},
                status=status.HTTP_200_OK
            )

        return Response(
            {"message": "Product added to wishlist."},
            status=status.HTTP_201_CREATED
        )


class RemoveFromWishlistView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def delete(self, request, product_id):
        wishlist = get_object_or_404(
            Wishlist,
            user=request.user
        )

        item = get_object_or_404(
            WishlistItem,
            wishlist=wishlist,
            product_id=product_id
        )

        item.delete()

        return Response(
            {"message": "Product removed from wishlist."},
            status=status.HTTP_200_OK
        )
