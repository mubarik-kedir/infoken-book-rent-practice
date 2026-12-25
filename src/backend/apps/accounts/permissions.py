"""Role-based permission classes for accounts endpoints."""

from rest_framework.permissions import BasePermission

from .models import Role


class IsAdminRole(BasePermission):
    """Allow access only to authenticated ADMIN users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.ADMIN
        )


class IsStaffOrAdmin(BasePermission):
    """Allow access only to authenticated STAFF or ADMIN users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {Role.STAFF, Role.ADMIN}
        )
