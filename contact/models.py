from django.db import models
from django.conf import settings


class ContactMessage(models.Model):

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        READ = "READ", "Read"
        RESPONDED = "RESPONDED", "Responded"
        CLOSED = "CLOSED", "Closed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="contact_messages",
        blank=True,
        null=True
    )

    name = models.CharField(max_length=150)

    email = models.EmailField(max_length=254)

    subject = models.CharField(max_length=200)

    message = models.TextField()

    admin_response = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "contact_contact_message"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} - {self.email}"