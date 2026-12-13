
from rest_framework import serializers

from .models import ContactMessage


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "name",
            "email",
            "subject",
            "message",
            "admin_response",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "admin_response",
            "status",
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "message": {
                "max_length": 5000
            }
        }

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Name cannot be empty."
            )

        return value

    def validate_subject(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Subject cannot be empty."
            )

        return value

    def validate_message(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Message cannot be empty."
            )

        if len(value) < 10:
            raise serializers.ValidationError(
                "Message must contain at least 10 characters."
            )

        if len(value) > 5000:
            raise serializers.ValidationError(
                "Message cannot exceed 5000 characters."
            )

        return value


class AdminContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "user",
            "name",
            "email",
            "subject",
            "message",
            "admin_response",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "name",
            "email",
            "subject",
            "message",
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "admin_response": {
                "max_length": 5000
            }
        }

    def validate_admin_response(self, value):
        return value.strip()
