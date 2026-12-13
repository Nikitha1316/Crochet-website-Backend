
from django.db import transaction

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsCustomerUser
from .models import CustomerProfile
from .serializers import CustomerProfileSerializer


class CustomerProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = CustomerProfileSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def get_object(self):
        with transaction.atomic():
            profile, _ = CustomerProfile.objects.get_or_create(
                user=self.request.user
            )

        return profile

    @transaction.atomic
    def perform_update(self, serializer):
        serializer.save()
