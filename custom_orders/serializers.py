
from rest_framework import serializers

from .models import CustomOrder


class CustomerCustomOrderSerializer(serializers.ModelSerializer):

    customer_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = CustomOrder

        fields = [
            "id",
            "customer_email",
            "title",
            "description",
            "reference_image",
            "size",
            "color",
            "quantity",
            "budget",
            "quoted_price",
            "quote_response",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "customer_email",
            "quoted_price",
            "quote_response",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate_title(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Title cannot be empty."
            )

        return value

    def validate_description(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Description cannot be empty."
            )

        return value

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Quantity must be at least 1."
            )

        return value

    def validate_budget(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                "Budget must be greater than zero."
            )

        return value

    def validate_reference_image(self, image):
        if image:
            if image.size > 5 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Reference image must not exceed 5 MB."
                )

            allowed_types = [
                "image/jpeg",
                "image/png",
                "image/webp",
            ]

            if getattr(image, "content_type", None) not in allowed_types:
                raise serializers.ValidationError(
                    "Only JPEG, PNG, and WebP images are allowed."
                )

        return image


class AdminCustomOrderSerializer(serializers.ModelSerializer):

    customer_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = CustomOrder

        fields = [
            "id",
            "user",
            "customer_email",
            "title",
            "description",
            "reference_image",
            "size",
            "color",
            "quantity",
            "budget",
            "quoted_price",
            "quote_response",
            "admin_notes",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields
