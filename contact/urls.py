from django.urls import path

from .views import (
    ContactMessageListCreateView,
    AdminContactMessageListView,
    AdminContactMessageDetailView,
)

urlpatterns = [
    path(
        "",
        ContactMessageListCreateView.as_view(),
        name="contact-messages"
    ),
    path(
        "admin/",
        AdminContactMessageListView.as_view(),
        name="admin-contact-messages"
    ),
    path(
        "admin/<int:pk>/",
        AdminContactMessageDetailView.as_view(),
        name="admin-contact-message-detail"
    ),
]