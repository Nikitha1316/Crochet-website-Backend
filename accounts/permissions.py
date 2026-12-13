
from rest_framework.permissions import BasePermission


class IsAdminUserRole(BasePermission):
    """
    Allows access only to active, authenticated administrators.
    """

    def has_permission(self, request, view):
        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.role == "ADMIN"
            and user.is_staff
            and user.is_superuser
        )


class IsCustomerUser(BasePermission):
    """
    Allows access only to active, authenticated customers.
    """

    def has_permission(self, request, view):
        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.role == "CUSTOMER"
        )
