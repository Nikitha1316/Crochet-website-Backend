
from django.db import models
from django.conf import settings
from django.db.models import Q


class CustomOrder(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        QUOTED = "QUOTED", "Quoted"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class QuoteResponse(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="custom_orders"
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    reference_image = models.ImageField(
        upload_to="custom_orders/references/",
        blank=True,
        null=True
    )

    size = models.CharField(max_length=100, blank=True)

    color = models.CharField(max_length=100, blank=True)

    quantity = models.PositiveIntegerField(default=1)

    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    quoted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    quote_response = models.CharField(
        max_length=10,
        choices=QuoteResponse.choices,
        default=QuoteResponse.PENDING
    )

    admin_notes = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "custom_orders_custom_order"
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="custom_order_quantity_min_one"
            ),
            models.CheckConstraint(
                condition=~Q(title=""),
                name="custom_order_title_not_empty"
            ),
            models.CheckConstraint(
                condition=~Q(description=""),
                name="custom_order_description_not_empty"
            ),
            models.CheckConstraint(
                condition=Q(budget__isnull=True) | Q(budget__gt=0),
                name="custom_order_budget_positive"
            ),
            models.CheckConstraint(
                condition=(
                    Q(quoted_price__isnull=True)
                    | Q(quoted_price__gt=0)
                ),
                name="custom_order_quote_positive"
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.email}"
