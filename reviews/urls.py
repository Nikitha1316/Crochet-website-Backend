from django.urls import path

from .views import (
    ProductReviewListCreateView,
    CustomerReviewDetailView,
)

urlpatterns = [
    path(
        "products/<int:product_id>/",
        ProductReviewListCreateView.as_view(),
        name="product-reviews"
    ),
    path(
        "my/<int:pk>/",
        CustomerReviewDetailView.as_view(),
        name="customer-review-detail"
    ),
]