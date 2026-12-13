from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import CustomOrder


@admin.register(CustomOrder)
class CustomOrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "quantity",
        "status",
        "quote_response",
        "quoted_price",
        "created_at",
    )

    list_filter = (
        "status",
        "quote_response",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "user__email",
    )

    readonly_fields = (
        "user",
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)
    list_per_page = 25
