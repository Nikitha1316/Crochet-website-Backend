
from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny, SAFE_METHODS

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from .permissions import IsAdminUserRole


class AdminWritePermissionMixin:

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]

        return [IsAdminUserRole()]


class CategoryViewSet(
    AdminWritePermissionMixin,
    viewsets.ModelViewSet
):
    serializer_class = CategorySerializer
    lookup_field = "slug"

    def get_queryset(self):
        queryset = Category.objects.all()

        is_admin = IsAdminUserRole().has_permission(
            self.request,
            self
        )

        if not is_admin:
            queryset = queryset.filter(is_active=True)

        return queryset


class ProductViewSet(
    AdminWritePermissionMixin,
    viewsets.ModelViewSet
):
    serializer_class = ProductSerializer
    lookup_field = "slug"

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "name",
        "description",
        "category__name",
    ]

    ordering_fields = [
        "price",
        "created_at",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = Product.objects.select_related(
            "category"
        ).all()

        is_admin = IsAdminUserRole().has_permission(
            self.request,
            self
        )

        if not is_admin:
            queryset = queryset.filter(
                is_active=True,
                category__is_active=True
            )

        return queryset
