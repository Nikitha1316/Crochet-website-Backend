
from django.db import transaction

from rest_framework import generics
from rest_framework.permissions import AllowAny

from accounts.permissions import IsAdminUserRole, IsCustomerUser

from .models import ContactMessage
from .serializers import (
    ContactMessageSerializer,
    AdminContactMessageSerializer,
)


class ContactMessageListCreateView(generics.ListCreateAPIView):
    serializer_class = ContactMessageSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [AllowAny()]

        return [IsCustomerUser()]

    def get_queryset(self):
        return ContactMessage.objects.filter(
            user=self.request.user
        ).select_related("user")

    def perform_create(self, serializer):
        user = (
            self.request.user
            if self.request.user.is_authenticated
            else None
        )

        serializer.save(user=user)


class AdminContactMessageListView(generics.ListAPIView):
    serializer_class = AdminContactMessageSerializer
    permission_classes = [IsAdminUserRole]

    queryset = ContactMessage.objects.select_related("user").all()


class AdminContactMessageDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = AdminContactMessageSerializer
    permission_classes = [IsAdminUserRole]

    def get_queryset(self):
        queryset = ContactMessage.objects.select_related("user").all()

        if self.request.method in ("PUT", "PATCH"):
            queryset = queryset.select_for_update()

        return queryset

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
