"""Rentals and rate setting API views (thin controllers delegating to services)."""

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsStaffOrAdmin

from . import services
from .serializers import (
    RateSettingCreateSerializer,
    RateSettingSerializer,
    RentalCreateSerializer,
    RentalSerializer,
)


def _parse_optional_bool(raw: str | None) -> bool | None:
    if raw is None or raw.strip() == "":
        return None
    lowered = raw.strip().lower()
    if lowered in {"true", "1", "yes"}:
        return True
    if lowered in {"false", "0", "no"}:
        return False
    return None


def _parse_optional_int(raw: str | None) -> int | None:
    if raw is None or raw.strip() == "":
        return None
    try:
        return int(raw.strip())
    except ValueError:
        return -1


@method_decorator(csrf_protect, name="dispatch")
class RateSettingsView(APIView):
    """View active/historical rates (staff/admin) or create new rate setting (admin only)."""

    permission_classes = (IsStaffOrAdmin,)

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdminRole()]
        return [IsStaffOrAdmin()]

    def get(self, request) -> Response:
        overview = services.get_rate_settings_overview()
        current = overview["current"]
        return Response(
            {
                "current": RateSettingSerializer(current).data if current else None,
                "history": RateSettingSerializer(overview["history"], many=True).data,
            }
        )

    def post(self, request) -> Response:
        serializer = RateSettingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            rate = services.create_rate_setting(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(RateSettingSerializer(rate).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class RentalListCreateView(APIView):
    """List rentals and issue new rentals (staff and admin only)."""

    permission_classes = (IsStaffOrAdmin,)

    def get(self, request) -> Response:
        active = _parse_optional_bool(request.query_params.get("active"))
        student_id = _parse_optional_int(request.query_params.get("student_id"))
        if student_id == -1:
            return Response(
                {"student_id": ["Student filter must be a valid integer ID."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        search = request.query_params.get("search", "")
        rentals = services.list_rentals(
            active=active,
            student_id=student_id,
            search=search,
        )
        return Response(RentalSerializer(rentals, many=True).data)

    def post(self, request) -> Response:
        serializer = RentalCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            rental = services.create_rental(
                student_id=serializer.validated_data["student_id"],
                copy_id=serializer.validated_data["copy_id"],
                issued_by=request.user,
            )
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(RentalSerializer(rental).data, status=status.HTTP_201_CREATED)


class MyRentalsView(APIView):
    """List only the currently authenticated user's rentals."""

    permission_classes = (IsAuthenticated,)

    def get(self, request) -> Response:
        rentals = services.list_my_rentals(request.user)
        return Response(RentalSerializer(rentals, many=True).data)
