"""Accounts API views (thin controllers delegating to services)."""

from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .permissions import IsAdminRole, IsStaffOrAdmin
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    RegisterSerializer,
    StaffCreateSerializer,
    StudentCreateSerializer,
    StudentUpdateSerializer,
    UserSerializer,
)


def _client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _parse_optional_bool(raw: str | None) -> bool | None:
    if raw is None or raw.strip() == "":
        return None
    lowered = raw.strip().lower()
    if lowered in {"true", "1", "yes"}:
        return True
    if lowered in {"false", "0", "no"}:
        return False
    return None


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfTokenView(APIView):
    """Set the CSRF cookie and return its token for browser clients."""

    permission_classes = (AllowAny,)

    def get(self, request) -> Response:
        return Response({"csrfToken": get_token(request)})


class MeView(APIView):
    """Return the currently authenticated user."""

    permission_classes = (IsAuthenticated,)

    def get(self, request) -> Response:
        return Response(UserSerializer(request.user).data)


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    """Student self-registration (creates an inactive account)."""

    permission_classes = (AllowAny,)

    def post(self, request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = services.register_student(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    """Authenticate a user and start a session."""

    permission_classes = (AllowAny,)

    def post(self, request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = services.login_user(
                request,
                login_id=serializer.validated_data["login_id"],
                password=serializer.validated_data["password"],
                client_ip=_client_ip(request),
            )
        except services.RateLimitExceededError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
                headers={"Retry-After": str(exc.retry_after)},
            )
        except services.InactiveAccountError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        except services.InvalidCredentialsError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(UserSerializer(user).data)


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    """Clear the current user session."""

    permission_classes = (IsAuthenticated,)

    def post(self, request) -> Response:
        services.logout_user(request)
        return Response({"detail": "Logged out."})


@method_decorator(csrf_protect, name="dispatch")
class ChangePasswordView(APIView):
    """Change the current user's password."""

    permission_classes = (IsAuthenticated,)

    def post(self, request) -> Response:
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.change_password(
                request,
                user=request.user,
                current_password=serializer.validated_data["current_password"],
                new_password=serializer.validated_data["new_password"],
            )
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Password changed successfully."})


@method_decorator(csrf_protect, name="dispatch")
class StudentListCreateView(APIView):
    """List/search students and add new student accounts (staff and admin)."""

    permission_classes = (IsStaffOrAdmin,)

    def get(self, request) -> Response:
        search = request.query_params.get("search", "")
        is_active = _parse_optional_bool(request.query_params.get("is_active"))
        students = services.list_students(search=search, is_active=is_active)
        return Response(UserSerializer(students, many=True).data)

    def post(self, request) -> Response:
        serializer = StudentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            student = services.create_student_by_staff(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(UserSerializer(student).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class StudentUpdateView(APIView):
    """Edit an existing student account/profile (staff and admin)."""

    permission_classes = (IsStaffOrAdmin,)

    def patch(self, request, student_id: int) -> Response:
        serializer = StudentUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            student = services.update_student(student_id, serializer.validated_data)
        except services.StudentNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(UserSerializer(student).data)


@method_decorator(csrf_protect, name="dispatch")
class StudentActivateView(APIView):
    """Activate a student account (staff and admin)."""

    permission_classes = (IsStaffOrAdmin,)

    def post(self, request, student_id: int) -> Response:
        try:
            student = services.activate_student(student_id)
        except services.StudentNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(UserSerializer(student).data)


@method_decorator(csrf_protect, name="dispatch")
class StaffCreateView(APIView):
    """Create a staff account (admin only)."""

    permission_classes = (IsAdminRole,)

    def post(self, request) -> Response:
        serializer = StaffCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            staff_user = services.create_staff_account(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(UserSerializer(staff_user).data, status=status.HTTP_201_CREATED)
