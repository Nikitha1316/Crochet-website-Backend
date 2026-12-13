
from django.urls import path

from .views import (
    CartView,
    AddToCartView,
    UpdateCartItemView,
    RemoveCartItemView,
    PlaceOrderView,
    CustomerOrderListView,
    CustomerOrderDetailView,
    AdminOrderListView,
    AdminOrderStatusUpdateView,
)

urlpatterns = [
    # Cart
    path("cart/", CartView.as_view(), name="cart"),
    path("cart/add/", AddToCartView.as_view(), name="add-to-cart"),
    path(
        "cart/update/<int:item_id>/",
        UpdateCartItemView.as_view(),
        name="update-cart-item"
    ),
    path(
        "cart/remove/<int:item_id>/",
        RemoveCartItemView.as_view(),
        name="remove-cart-item"
    ),

    # Orders
    path("orders/place/", PlaceOrderView.as_view(), name="place-order"),
    path("orders/my/", CustomerOrderListView.as_view(), name="my-orders"),
    path(
        "orders/my/<int:pk>/",
        CustomerOrderDetailView.as_view(),
        name="my-order-detail"
    ),

    # Admin orders
    path("orders/admin/", AdminOrderListView.as_view(), name="admin-orders"),
    path(
        "orders/admin/<int:order_id>/status/",
        AdminOrderStatusUpdateView.as_view(),
        name="admin-order-status"
    ),
]
