"""Integration tests for authentication and student management API endpoints."""

import pytest
from apps.accounts.models import Role, User
from django.core.cache import cache
from rest_framework.test import APIClient

STRONG_PASSWORD = "Library!Pass2026"
NEW_PASSWORD = "Updated!Pass2027"


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        login_id="admin/01",
        password=STRONG_PASSWORD,
        full_name="System Admin",
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        login_id="staff/01",
        password=STRONG_PASSWORD,
        full_name="Library Staff",
        role=Role.STAFF,
        is_active=True,
    )


@pytest.fixture
def active_student(db):
    from apps.accounts import services

    return services.create_student_by_staff(
        university_id="UGR/5000/15",
        full_name="Active Student",
        password=STRONG_PASSWORD,
        department="Software Engineering",
        year=2,
        is_active=True,
    )


def _login_client(login_id: str, password: str = STRONG_PASSWORD) -> APIClient:
    client = APIClient()
    response = client.post(
        "/api/auth/login",
        {"login_id": login_id, "password": password},
        format="json",
    )
    assert response.status_code == 200
    return client


@pytest.mark.django_db
def test_csrf_endpoint_and_enforcement(active_student):
    client = APIClient(enforce_csrf_checks=True)

    # POST without CSRF token is rejected
    blocked = client.post(
        "/api/auth/login",
        {"login_id": active_student.login_id, "password": STRONG_PASSWORD},
        format="json",
    )
    assert blocked.status_code == 403

    # Fetch CSRF cookie + token, then login succeeds
    csrf_resp = client.get("/api/auth/csrf")
    assert csrf_resp.status_code == 200
    token = csrf_resp.json()["csrfToken"]
    assert token

    allowed = client.post(
        "/api/auth/login",
        {"login_id": active_student.login_id, "password": STRONG_PASSWORD},
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert allowed.status_code == 200
    assert allowed.json()["login_id"] == active_student.login_id


@pytest.mark.django_db
def test_student_register_duplicate_id_and_inactive_login_then_activate(staff_user):
    anon = APIClient()

    # Register inactive student with "/" in university_id
    payload = {
        "university_id": "UGR/1234/15",
        "full_name": "Selam Tesfaye",
        "phone": "0911000000",
        "email": "selam@example.com",
        "department": "Computer Science",
        "year": 3,
        "password": STRONG_PASSWORD,
    }
    reg_resp = anon.post("/api/auth/register", payload, format="json")
    assert reg_resp.status_code == 201
    created = reg_resp.json()
    assert created["login_id"] == "UGR/1234/15"
    assert created["role"] == Role.STUDENT
    assert created["is_active"] is False
    assert "password" not in created

    # Duplicate ID rejected
    dup_resp = anon.post("/api/auth/register", payload, format="json")
    assert dup_resp.status_code == 400
    assert "login_id" in dup_resp.json() or "university_id" in dup_resp.json()

    # Duplicate university_id with a different login_id also rejected
    dup_uni_payload = {**payload, "login_id": "UGR/9999/15"}
    dup_uni_resp = anon.post("/api/auth/register", dup_uni_payload, format="json")
    assert dup_uni_resp.status_code == 400
    assert "university_id" in dup_uni_resp.json()

    # Inactive student cannot log in
    inactive_login = anon.post(
        "/api/auth/login",
        {"login_id": "UGR/1234/15", "password": STRONG_PASSWORD},
        format="json",
    )
    assert inactive_login.status_code == 403

    # Staff activates the student
    staff_client = _login_client(staff_user.login_id)
    activate_resp = staff_client.post(f"/api/students/{created['id']}/activate")
    assert activate_resp.status_code == 200
    assert activate_resp.json()["is_active"] is True

    # Student can now log in
    active_login = anon.post(
        "/api/auth/login",
        {"login_id": "UGR/1234/15", "password": STRONG_PASSWORD},
        format="json",
    )
    assert active_login.status_code == 200
    assert active_login.json()["is_active"] is True


@pytest.mark.django_db
def test_wrong_password_and_rate_limiting(active_student, settings):
    settings.LOGIN_RATE_LIMIT_ATTEMPTS = 3
    settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS = 300

    client = APIClient()
    for _ in range(3):
        resp = client.post(
            "/api/auth/login",
            {"login_id": active_student.login_id, "password": "WrongPassword!9"},
            format="json",
        )
        assert resp.status_code == 401

    limited = client.post(
        "/api/auth/login",
        {"login_id": active_student.login_id, "password": STRONG_PASSWORD},
        format="json",
    )
    assert limited.status_code == 429
    assert "Retry-After" in limited.headers


@pytest.mark.django_db
def test_me_change_password_and_logout(active_student):
    client = _login_client(active_student.login_id)

    me_resp = client.get("/api/auth/me")
    assert me_resp.status_code == 200
    assert me_resp.json()["login_id"] == active_student.login_id

    # Weak password rejected by Django password validators
    weak_resp = client.post(
        "/api/auth/change-password",
        {"current_password": STRONG_PASSWORD, "new_password": "password"},
        format="json",
    )
    assert weak_resp.status_code == 400
    assert "new_password" in weak_resp.json()

    # Wrong current password rejected
    wrong_resp = client.post(
        "/api/auth/change-password",
        {"current_password": "WrongPassword!9", "new_password": NEW_PASSWORD},
        format="json",
    )
    assert wrong_resp.status_code == 400
    assert "current_password" in wrong_resp.json()

    # Valid password change succeeds and keeps session alive
    ok_resp = client.post(
        "/api/auth/change-password",
        {"current_password": STRONG_PASSWORD, "new_password": NEW_PASSWORD},
        format="json",
    )
    assert ok_resp.status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    # Logout ends session
    logout_resp = client.post("/api/auth/logout")
    assert logout_resp.status_code == 200
    assert client.get("/api/auth/me").status_code == 403

    # New password works for login
    _login_client(active_student.login_id, NEW_PASSWORD)


@pytest.mark.django_db
def test_student_calling_staff_and_admin_endpoints_gets_403(active_student):
    client = _login_client(active_student.login_id)

    assert client.get("/api/students").status_code == 403
    assert (
        client.post(
            "/api/students",
            {
                "university_id": "UGR/8888/15",
                "full_name": "Nope",
                "password": STRONG_PASSWORD,
            },
            format="json",
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/students/{active_student.id}",
            {"department": "Hacked"},
            format="json",
        ).status_code
        == 403
    )
    assert client.post(f"/api/students/{active_student.id}/activate").status_code == 403
    assert (
        client.post(
            "/api/staff",
            {
                "login_id": "staff/evil",
                "full_name": "Evil Staff",
                "password": STRONG_PASSWORD,
            },
            format="json",
        ).status_code
        == 403
    )


@pytest.mark.django_db
def test_admin_creates_staff_and_staff_cannot_create_staff(admin_user, staff_user):
    admin_client = _login_client(admin_user.login_id)
    create_resp = admin_client.post(
        "/api/staff",
        {
            "login_id": "staff/02",
            "full_name": "Second Librarian",
            "phone": "0922000000",
            "email": "staff2@example.com",
            "password": STRONG_PASSWORD,
        },
        format="json",
    )
    assert create_resp.status_code == 201
    assert create_resp.json()["role"] == Role.STAFF
    assert create_resp.json()["is_active"] is True

    staff_client = _login_client(staff_user.login_id)
    forbidden = staff_client.post(
        "/api/staff",
        {
            "login_id": "staff/03",
            "full_name": "Unauthorized Staff",
            "password": STRONG_PASSWORD,
        },
        format="json",
    )
    assert forbidden.status_code == 403


@pytest.mark.django_db
def test_staff_lists_searches_adds_and_edits_students(staff_user):
    client = _login_client(staff_user.login_id)

    # Add student
    add_resp = client.post(
        "/api/students",
        {
            "university_id": "UGR/7001/16",
            "full_name": "Dawit Mekonnen",
            "department": "Electrical Engineering",
            "year": 4,
            "password": STRONG_PASSWORD,
            "is_active": True,
        },
        format="json",
    )
    assert add_resp.status_code == 201
    student_id = add_resp.json()["id"]

    # List & search
    search_resp = client.get("/api/students", {"search": "Dawit"})
    assert search_resp.status_code == 200
    assert len(search_resp.json()) == 1
    assert search_resp.json()[0]["login_id"] == "UGR/7001/16"

    # Search by university_id containing "/"
    id_search_resp = client.get("/api/students", {"search": "7001/16"})
    assert id_search_resp.status_code == 200
    assert len(id_search_resp.json()) == 1

    # Filter by active status
    inactive_resp = client.get("/api/students", {"is_active": "false"})
    assert inactive_resp.status_code == 200
    assert all(s["is_active"] is False for s in inactive_resp.json())

    # Edit student
    patch_resp = client.patch(
        f"/api/students/{student_id}",
        {"department": "Computer Engineering", "year": 5},
        format="json",
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["student_profile"]["department"] == "Computer Engineering"
    assert updated["student_profile"]["year"] == 5
