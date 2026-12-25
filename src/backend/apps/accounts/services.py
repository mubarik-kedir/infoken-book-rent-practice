"""Accounts services (business rules, validation, transactions, rate limiting)."""

from django.conf import settings
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import QuerySet

from . import repositories
from .models import Role, User


class AccountsServiceError(Exception):
    """Base domain error for accounts operations."""


class FieldValidationError(AccountsServiceError):
    """Raised when input violates a business rule on one or more fields."""

    def __init__(self, errors: dict[str, list[str]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


class InvalidCredentialsError(AccountsServiceError):
    """Raised when login_id or password is wrong."""


class InactiveAccountError(AccountsServiceError):
    """Raised when credentials are valid but the user account is inactive."""


class RateLimitExceededError(AccountsServiceError):
    """Raised when login attempts exceed the configured rate limit."""

    def __init__(self, retry_after: int) -> None:
        self.retry_after = retry_after
        super().__init__("Too many failed login attempts. Please try again later.")


class StudentNotFoundError(AccountsServiceError):
    """Raised when a student record does not exist."""


def _rate_limit_key(client_ip: str, login_id: str) -> str:
    safe_ip = (client_ip or "unknown").strip()
    safe_id = (login_id or "").strip().lower()
    return f"auth:login_attempts:{safe_ip}:{safe_id}"


def _check_login_rate_limit(client_ip: str, login_id: str) -> None:
    key = _rate_limit_key(client_ip, login_id)
    attempts = cache.get(key, 0)
    if attempts >= settings.LOGIN_RATE_LIMIT_ATTEMPTS:
        raise RateLimitExceededError(settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS)


def _record_failed_login(client_ip: str, login_id: str) -> None:
    key = _rate_limit_key(client_ip, login_id)
    window = settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS
    attempts = cache.get(key, 0)
    cache.set(key, attempts + 1, timeout=window)


def _clear_failed_logins(client_ip: str, login_id: str) -> None:
    cache.delete(_rate_limit_key(client_ip, login_id))


def _validate_password_for_user(password: str, field_name: str, user: User | None = None) -> None:
    try:
        validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise FieldValidationError({field_name: list(exc.messages)}) from exc


def _create_student_account(
    *,
    university_id: str,
    login_id: str,
    password: str,
    full_name: str,
    phone: str,
    email: str,
    department: str,
    year: int | None,
    is_active: bool,
) -> User:
    clean_university_id = university_id.strip()
    clean_login_id = (login_id or clean_university_id).strip()

    errors: dict[str, list[str]] = {}
    if not clean_university_id:
        errors["university_id"] = ["University ID is required."]
    if not clean_login_id:
        errors["login_id"] = ["Login ID is required."]
    if clean_login_id and repositories.login_id_exists(clean_login_id):
        errors["login_id"] = ["A user with this login ID already exists."]
    if clean_university_id and repositories.university_id_exists(clean_university_id):
        errors["university_id"] = ["A student with this university ID already exists."]
    if errors:
        raise FieldValidationError(errors)

    candidate = User(
        login_id=clean_login_id,
        full_name=full_name.strip(),
        email=email.strip(),
        phone=phone.strip(),
        role=Role.STUDENT,
    )
    _validate_password_for_user(password, "password", user=candidate)

    try:
        with transaction.atomic():
            user = repositories.create_user(
                login_id=clean_login_id,
                password=password,
                full_name=full_name.strip(),
                phone=phone.strip(),
                email=email.strip(),
                role=Role.STUDENT,
                is_active=is_active,
                is_staff=False,
            )
            profile = repositories.create_student_profile(
                user=user,
                university_id=clean_university_id,
                department=department.strip(),
                year=year,
            )
            user.student_profile = profile
            return user
    except IntegrityError as exc:
        raise FieldValidationError(
            {"login_id": ["A user or student with this ID already exists."]}
        ) from exc


def register_student(
    *,
    university_id: str,
    password: str,
    full_name: str,
    login_id: str = "",
    phone: str = "",
    email: str = "",
    department: str = "",
    year: int | None = None,
) -> User:
    """Self-register a student account. Account stays inactive until staff activates it."""
    return _create_student_account(
        university_id=university_id,
        login_id=login_id,
        password=password,
        full_name=full_name,
        phone=phone,
        email=email,
        department=department,
        year=year,
        is_active=False,
    )


def create_student_by_staff(
    *,
    university_id: str,
    password: str,
    full_name: str,
    login_id: str = "",
    phone: str = "",
    email: str = "",
    department: str = "",
    year: int | None = None,
    is_active: bool = True,
) -> User:
    """Add a student account by staff or admin."""
    return _create_student_account(
        university_id=university_id,
        login_id=login_id,
        password=password,
        full_name=full_name,
        phone=phone,
        email=email,
        department=department,
        year=year,
        is_active=is_active,
    )


def create_staff_account(
    *,
    login_id: str,
    password: str,
    full_name: str,
    phone: str = "",
    email: str = "",
) -> User:
    """Create a STAFF user account (admin only)."""
    clean_login_id = login_id.strip()
    if not clean_login_id:
        raise FieldValidationError({"login_id": ["Login ID is required."]})
    if repositories.login_id_exists(clean_login_id):
        raise FieldValidationError({"login_id": ["A user with this login ID already exists."]})

    candidate = User(
        login_id=clean_login_id,
        full_name=full_name.strip(),
        email=email.strip(),
        phone=phone.strip(),
        role=Role.STAFF,
    )
    _validate_password_for_user(password, "password", user=candidate)

    try:
        return repositories.create_user(
            login_id=clean_login_id,
            password=password,
            full_name=full_name.strip(),
            phone=phone.strip(),
            email=email.strip(),
            role=Role.STAFF,
            is_active=True,
            is_staff=False,
        )
    except IntegrityError as exc:
        raise FieldValidationError(
            {"login_id": ["A user with this login ID already exists."]}
        ) from exc


def login_user(request, *, login_id: str, password: str, client_ip: str) -> User:
    """Authenticate a user with rate limiting and start a Django session."""
    clean_login_id = login_id.strip()
    _check_login_rate_limit(client_ip, clean_login_id)

    user = repositories.get_user_by_login_id(clean_login_id)
    if user is None or not user.check_password(password):
        _record_failed_login(client_ip, clean_login_id)
        raise InvalidCredentialsError("Invalid login ID or password.")

    if not user.is_active:
        raise InactiveAccountError(
            "Your account is inactive. Please wait for staff activation."
        )

    _clear_failed_logins(client_ip, clean_login_id)
    auth_login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return user


def logout_user(request) -> None:
    """End the current Django session."""
    auth_logout(request)


def change_password(
    request,
    *,
    user: User,
    current_password: str,
    new_password: str,
) -> None:
    """Validate and update the authenticated user's password."""
    if not user.check_password(current_password):
        raise FieldValidationError({"current_password": ["Current password is incorrect."]})

    _validate_password_for_user(new_password, "new_password", user=user)
    user.set_password(new_password)
    repositories.save_user(user, update_fields=["password"])
    update_session_auth_hash(request, user)


def list_students(*, search: str = "", is_active: bool | None = None) -> QuerySet[User]:
    return repositories.list_students(search=search.strip(), is_active=is_active)


def update_student(student_id: int, data: dict) -> User:
    """Update allowed student account and profile fields."""
    student = repositories.get_student_by_id(student_id)
    if student is None:
        raise StudentNotFoundError("Student not found.")

    errors: dict[str, list[str]] = {}
    if "login_id" in data:
        new_login_id = data["login_id"].strip()
        if not new_login_id:
            errors["login_id"] = ["Login ID cannot be empty."]
        elif repositories.login_id_exists(new_login_id, exclude_user_id=student.pk):
            errors["login_id"] = ["A user with this login ID already exists."]

    if "university_id" in data:
        new_uni_id = data["university_id"].strip()
        if not new_uni_id:
            errors["university_id"] = ["University ID cannot be empty."]
        elif repositories.university_id_exists(new_uni_id, exclude_user_id=student.pk):
            errors["university_id"] = ["A student with this university ID already exists."]

    if errors:
        raise FieldValidationError(errors)

    user_fields: list[str] = []
    for field in ("login_id", "full_name", "phone", "email"):
        if field in data:
            setattr(student, field, data[field].strip())
            user_fields.append(field)
    if "is_active" in data:
        student.is_active = data["is_active"]
        user_fields.append("is_active")

    profile_fields_present = any(k in data for k in ("university_id", "department", "year"))

    try:
        with transaction.atomic():
            if user_fields:
                repositories.save_user(student, update_fields=user_fields)

            if profile_fields_present:
                profile = getattr(student, "student_profile", None)
                if profile is None:
                    uni_id = data.get("university_id", "").strip()
                    if not uni_id:
                        raise FieldValidationError(
                            {"university_id": ["University ID is required to create a profile."]}
                        )
                    profile = repositories.create_student_profile(
                        user=student,
                        university_id=uni_id,
                        department=data.get("department", "").strip(),
                        year=data.get("year"),
                    )
                    student.student_profile = profile
                else:
                    profile_update_fields: list[str] = []
                    if "university_id" in data:
                        profile.university_id = data["university_id"].strip()
                        profile_update_fields.append("university_id")
                    if "department" in data:
                        profile.department = data["department"].strip()
                        profile_update_fields.append("department")
                    if "year" in data:
                        profile.year = data["year"]
                        profile_update_fields.append("year")
                    if profile_update_fields:
                        repositories.save_student_profile(
                            profile,
                            update_fields=profile_update_fields,
                        )
    except IntegrityError as exc:
        raise FieldValidationError(
            {"login_id": ["A user or student with this ID already exists."]}
        ) from exc

    return repositories.get_student_by_id(student_id) or student


def activate_student(student_id: int) -> User:
    """Activate a student account so they can log in."""
    student = repositories.get_student_by_id(student_id)
    if student is None:
        raise StudentNotFoundError("Student not found.")

    if not student.is_active:
        student.is_active = True
        repositories.save_user(student, update_fields=["is_active"])
    return student
