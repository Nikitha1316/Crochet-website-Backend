
from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CustomerRegistrationView,
    CustomLoginView,
    LogoutView,
    CustomerDashboardView,
    AdminDashboardView,
)


urlpatterns = [
    path(
        "register/",
        CustomerRegistrationView.as_view(),
        name="customer-register"
    ),
    path(
        "login/",
        CustomLoginView.as_view(),
        name="customer-login"
    ),
    path(
        "token/refresh/",
        TokenRefreshView.as_view(permission_classes=[AllowAny]),
        name="token-refresh"
    ),
    path(
        "customer/dashboard/",
        CustomerDashboardView.as_view(),
        name="customer-dashboard"
    ),
    path(
        "admin/dashboard/",
        AdminDashboardView.as_view(),
        name="admin-dashboard"
    ),
    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),
]
