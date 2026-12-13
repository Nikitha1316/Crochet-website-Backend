
from rest_framework import serializers

from .models import ProductReview


class ProductReviewSerializer(serializers.ModelSerializer):
    customer_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = ProductReview
        fields = [
            "id",
            "product",
            "customer_email",
            "rating",
            "comment",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "product",
            "customer_email",
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "comment": {
                "max_length": 2000
            }
        }

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Rating must be between 1 and 5."
            )
        return value

    def validate_comment(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Review comment cannot be empty."
            )

        return value
