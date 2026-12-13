
from django.urls import path

from .views import (
    CustomerCustomOrderListCreateView,
    CustomerCustomOrderDetailView,
    CustomerQuoteResponseView,
    AdminCustomOrderListView,
    AdminCustomOrderUpdateView,
)

urlpatterns = [
    # Customer APIs
    path(
        "",
        CustomerCustomOrderListCreateView.as_view(),
        name="customer-custom-orders"
    ),
    path(
        "<int:pk>/",
        CustomerCustomOrderDetailView.as_view(),
        name="customer-custom-order-detail"
    ),
    path(
        "<int:order_id>/quote-response/",
        CustomerQuoteResponseView.as_view(),
        name="custom-order-quote-response"
    ),

    # Admin APIs
    path(
        "admin/",
        AdminCustomOrderListView.as_view(),
        name="admin-custom-orders"
    ),
    path(
        "admin/<int:order_id>/",
        AdminCustomOrderUpdateView.as_view(),
        name="admin-custom-order-update"
    ),
]
