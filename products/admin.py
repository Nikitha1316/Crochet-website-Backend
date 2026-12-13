
from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "slug",
    )

    list_filter = (
        "is_active",
    )

    readonly_fields = (
        "slug",
        "created_at",
    )

    ordering = (
        "name",
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "price",
        "stock_quantity",
        "is_featured",
        "is_active",
        "is_made_to_order",
    )

    search_fields = (
        "name",
        "description",
        "category__name",
    )

    list_filter = (
        "category",
        "is_featured",
        "is_active",
        "is_made_to_order",
    )

    list_editable = (
        "price",
        "stock_quantity",
        "is_featured",
        "is_active",
        "is_made_to_order",
    )

    readonly_fields = (
        "slug",
        "created_at",
        "updated_at",
    )

    ordering = (
        "-created_at",
    )
