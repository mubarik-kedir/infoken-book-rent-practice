"""Unit tests for accounts service logic."""

import pytest
from apps.accounts import services
from apps.accounts.models import Role, StudentProfile, User
from django.core.cache import cache
from django.test import RequestFactory

STRONG_PASSWORD = "Library!Pass2026"


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
def test_register_student_creates_inactive_user_and_profile_with_slash_id():
    user = services.register_student(
        university_id="UGR/1234/15",
        full_name="Abebe Bikila",
        password=STRONG_PASSWORD,
        department="Computer Science",
        year=3,
    )

    assert user.login_id == "UGR/1234/15"
    assert user.role == Role.STUDENT
    assert user.is_active is False
    profile = StudentProfile.objects.get(user=user)
    assert profile.university_id == "UGR/1234/15"
    assert profile.department == "Computer Science"
    assert profile.year == 3


@pytest.mark.django_db
def test_register_student_rejects_duplicate_ids():
    services.register_student(
        university_id="UGR/1000/15",
        login_id="UGR/1000/15",
        full_name="First Student",
        password=STRONG_PASSWORD,
    )

    with pytest.raises(services.FieldValidationError) as exc_info:
        services.register_student(
            university_id="UGR/1000/15",
            login_id="UGR/1000/15",
            full_name="Second Student",
            password=STRONG_PASSWORD,
        )

    assert "login_id" in exc_info.value.errors
    assert "university_id" in exc_info.value.errors
    assert User.objects.filter(login_id="UGR/1000/15").count() == 1


@pytest.mark.django_db
def test_register_student_enforces_django_password_validators():
    with pytest.raises(services.FieldValidationError) as exc_info:
        services.register_student(
            university_id="UGR/2222/15",
            full_name="Weak Password",
            password="123",
        )

    assert "password" in exc_info.value.errors


@pytest.mark.django_db
def test_login_rate_limit_blocks_after_max_attempts(settings):
    settings.LOGIN_RATE_LIMIT_ATTEMPTS = 3
    settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS = 300

    services.create_student_by_staff(
        university_id="UGR/3333/15",
        full_name="Active Student",
        password=STRONG_PASSWORD,
        is_active=True,
    )

    factory = RequestFactory()
    for _ in range(3):
        request = factory.post("/api/auth/login")
        with pytest.raises(services.InvalidCredentialsError):
            services.login_user(
                request,
                login_id="UGR/3333/15",
                password="WrongPassword!9",
                client_ip="127.0.0.1",
            )

    request = factory.post("/api/auth/login")
    with pytest.raises(services.RateLimitExceededError):
        services.login_user(
            request,
            login_id="UGR/3333/15",
            password=STRONG_PASSWORD,
            client_ip="127.0.0.1",
        )
