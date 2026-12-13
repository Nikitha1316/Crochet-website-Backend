
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status, serializers
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminUserRole

from .models import CustomOrder
from .serializers import (
    CustomerCustomOrderSerializer,
    AdminCustomOrderSerializer,
)


class CustomerCustomOrderListCreateView(generics.ListCreateAPIView):
    serializer_class = CustomerCustomOrderSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return CustomOrder.objects.filter(
            user=self.request.user
        ).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CustomerCustomOrderDetailView(generics.RetrieveAPIView):
    serializer_class = CustomerCustomOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CustomOrder.objects.filter(
            user=self.request.user
        )


class AdminCustomOrderListView(generics.ListAPIView):
    serializer_class = AdminCustomOrderSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    queryset = CustomOrder.objects.select_related("user").all()


class AdminCustomOrderUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    STATUS_TRANSITIONS = {
        CustomOrder.Status.PENDING: [
            CustomOrder.Status.UNDER_REVIEW,
            CustomOrder.Status.CANCELLED,
        ],
        CustomOrder.Status.UNDER_REVIEW: [
            CustomOrder.Status.QUOTED,
            CustomOrder.Status.REJECTED,
            CustomOrder.Status.CANCELLED,
        ],
        CustomOrder.Status.QUOTED: [
            CustomOrder.Status.CANCELLED,
        ],
        CustomOrder.Status.APPROVED: [
            CustomOrder.Status.IN_PROGRESS,
            CustomOrder.Status.CANCELLED,
        ],
        CustomOrder.Status.IN_PROGRESS: [
            CustomOrder.Status.COMPLETED,
        ],
        CustomOrder.Status.COMPLETED: [],
        CustomOrder.Status.REJECTED: [],
        CustomOrder.Status.CANCELLED: [],
    }

    @transaction.atomic
    def patch(self, request, order_id):
        order = get_object_or_404(
            CustomOrder.objects.select_for_update(),
            pk=order_id
        )

        allowed_fields = {
            "quoted_price",
            "admin_notes",
            "status",
        }

        submitted_fields = set(request.data.keys())

        if not submitted_fields:
            raise ValidationError(
                "Provide at least one field to update."
            )

        invalid_fields = submitted_fields - allowed_fields

        if invalid_fields:
            raise ValidationError({
                "fields": (
                    "These fields cannot be updated here: "
                    + ", ".join(sorted(invalid_fields))
                )
            })

        if "admin_notes" in request.data:
            admin_notes = request.data["admin_notes"]

            if not isinstance(admin_notes, str):
                raise ValidationError({
                    "admin_notes": "Admin notes must be text."
                })

            order.admin_notes = admin_notes.strip()

        if "quoted_price" in request.data:

            if order.quote_response != CustomOrder.QuoteResponse.PENDING:
                raise ValidationError({
                    "quoted_price": (
                        "A quotation cannot be changed after "
                        "the customer has responded."
                    )
                })

            price = request.data["quoted_price"]

            if price is None:
                order.quoted_price = None
            else:
                try:
                    price = serializers.DecimalField(
                        max_digits=10,
                        decimal_places=2,
                        min_value=Decimal("0.01")
                    ).run_validation(price)

                except ValidationError as exc:
                    raise ValidationError({
                        "quoted_price": exc.detail
                    })

                order.quoted_price = price

        if "status" in request.data:
            new_status = request.data["status"]

            if new_status not in CustomOrder.Status.values:
                raise ValidationError({
                    "status": "Invalid custom order status."
                })

            allowed_transitions = self.STATUS_TRANSITIONS.get(
                order.status,
                []
            )

            if new_status not in allowed_transitions:
                raise ValidationError({
                    "status": (
                        f"Cannot change status from {order.status} "
                        f"to {new_status}."
                    )
                })

            if new_status == CustomOrder.Status.QUOTED:
                if (
                    order.quoted_price is None
                    or order.quoted_price <= 0
                ):
                    raise ValidationError({
                        "quoted_price": (
                            "Set a valid quotation before issuing it."
                        )
                    })

                order.quote_response = (
                    CustomOrder.QuoteResponse.PENDING
                )

            order.status = new_status

        order.save()

        return Response(
            AdminCustomOrderSerializer(order).data,
            status=status.HTTP_200_OK
        )


class CustomerQuoteResponseView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, order_id):
        order = get_object_or_404(
            CustomOrder.objects.select_for_update(),
            pk=order_id,
            user=request.user
        )

        if order.status != CustomOrder.Status.QUOTED:
            raise ValidationError(
                "This custom order does not have an active quotation."
            )

        if (
            order.quoted_price is None
            or order.quoted_price <= 0
        ):
            raise ValidationError(
                "The admin has not provided a valid quotation."
            )

        if (
            order.quote_response
            != CustomOrder.QuoteResponse.PENDING
        ):
            raise ValidationError(
                "You have already responded to this quotation."
            )

        response_value = request.data.get("response")

        if response_value not in [
            CustomOrder.QuoteResponse.ACCEPTED,
            CustomOrder.QuoteResponse.REJECTED,
        ]:
            raise ValidationError({
                "response": "Choose ACCEPTED or REJECTED."
            })

        order.quote_response = response_value

        if response_value == CustomOrder.QuoteResponse.ACCEPTED:
            order.status = CustomOrder.Status.APPROVED
        else:
            order.status = CustomOrder.Status.REJECTED

        order.save(
            update_fields=[
                "quote_response",
                "status",
                "updated_at",
            ]
        )

        return Response(
            CustomerCustomOrderSerializer(order).data,
            status=status.HTTP_200_OK
        )
