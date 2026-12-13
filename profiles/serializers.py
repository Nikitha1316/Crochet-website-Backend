
import re

from rest_framework import serializers

from .models import CustomerProfile


class CustomerProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(
        source="user.first_name",
        max_length=100
    )

    last_name = serializers.CharField(
        source="user.last_name",
        max_length=100,
        required=False,
        allow_blank=True
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    role = serializers.CharField(
        source="user.role",
        read_only=True
    )

    class Meta:
        model = CustomerProfile
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "role",
            "phone_number",
            "delivery_address",
            "city",
            "state",
            "postal_code",
            "profile_picture",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "email",
            "role",
            "created_at",
            "updated_at",
        ]

    def validate_phone_number(self, value):
        value = value.strip()

        if value and not re.fullmatch(r"\+?[0-9]{7,15}", value):
            raise serializers.ValidationError(
                "Enter a valid phone number containing 7 to 15 digits."
            )

        return value

    def validate_profile_picture(self, value):
        if value:
            if value.size > 5 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Profile picture must not exceed 5 MB."
                )

            allowed_types = [
                "image/jpeg",
                "image/png",
                "image/webp",
            ]

            if getattr(value, "content_type", None) not in allowed_types:
                raise serializers.ValidationError(
                    "Only JPEG, PNG, and WebP images are allowed."
                )

        return value

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})

        for field, value in user_data.items():
            setattr(instance.user, field, value)

        if user_data:
            instance.user.save(
                update_fields=list(user_data.keys())
            )

        return super().update(instance, validated_data)
