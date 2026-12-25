"""Integration tests for borrowing, RateSetting, and My rentals endpoints."""

from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts import services as accounts_services
from apps.accounts.models import Role, User
from apps.books import services as books_services
from apps.books.models import CopyStatus
from django.utils import timezone
from rest_framework.test import APIClient

STRONG_PASSWORD = "Library!Pass2026"


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        login_id="admin/rent",
        password=STRONG_PASSWORD,
        full_name="Rent Admin",
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        login_id="staff/rent",
        password=STRONG_PASSWORD,
        full_name="Rent Staff",
        role=Role.STAFF,
        is_active=True,
    )


@pytest.fixture
def two_students_and_inactive(db):
    s1 = accounts_services.create_student_by_staff(
        university_id="UGR/7101/16",
        full_name="Student A",
        password=STRONG_PASSWORD,
        is_active=True,
    )
    s2 = accounts_services.create_student_by_staff(
        university_id="UGR/7102/16",
        full_name="Student B",
        password=STRONG_PASSWORD,
        is_active=True,
    )
    inactive = accounts_services.register_student(
        university_id="UGR/7103/16",
        full_name="Student Inactive",
        password=STRONG_PASSWORD,
    )
    return s1, s2, inactive


@pytest.fixture
def copies(db):
    cat = books_services.create_category(name="Literature")
    book = books_services.create_book(title="Dune", category_id=cat.id)
    c1 = books_services.add_book_copy(book_id=book.id, copy_code="DN-1")
    c2 = books_services.add_book_copy(book_id=book.id, copy_code="DN-2")
    c3 = books_services.add_book_copy(book_id=book.id, copy_code="DN-3")
    c_damaged = books_services.add_book_copy(
        book_id=book.id,
        copy_code="DN-4",
        status=CopyStatus.DAMAGED,
    )
    return c1, c2, c3, c_damaged


def _login(login_id: str) -> APIClient:
    client = APIClient()
    resp = client.post(
        "/api/auth/login",
        {"login_id": login_id, "password": STRONG_PASSWORD},
        format="json",
    )
    assert resp.status_code == 200
    return client


@pytest.mark.django_db
def test_rate_setting_permissions_and_update(admin_user, staff_user, two_students_and_inactive):
    s1, _, _ = two_students_and_inactive

    student_client = _login(s1.login_id)
    assert student_client.get("/api/settings/rates").status_code == 403
    assert (
        student_client.post(
            "/api/settings/rates",
            {
                "daily_rate": "1.00",
                "late_rate": "1.50",
                "loan_days": 10,
                "max_extensions": 1,
                "max_active": 3,
            },
            format="json",
        ).status_code
        == 403
    )

    staff_client = _login(staff_user.login_id)
    get_resp = staff_client.get("/api/settings/rates")
    assert get_resp.status_code == 200
    assert get_resp.json()["current"]["daily_rate"] == "0.50"
    assert (
        staff_client.post(
            "/api/settings/rates",
            {
                "daily_rate": "1.00",
                "late_rate": "1.50",
                "loan_days": 10,
                "max_extensions": 1,
                "max_active": 3,
            },
            format="json",
        ).status_code
        == 403
    )

    admin_client = _login(admin_user.login_id)
    post_resp = admin_client.post(
        "/api/settings/rates",
        {
            "daily_rate": "1.00",
            "late_rate": "1.50",
            "loan_days": 12,
            "max_extensions": 1,
            "max_active": 2,
        },
        format="json",
    )
    assert post_resp.status_code == 201
    assert Decimal(post_resp.json()["daily_rate"]) == Decimal("1.00")
    assert post_resp.json()["loan_days"] == 12


@pytest.mark.django_db
def test_borrow_due_date_refusals_and_student_only_sees_own_rentals(
    staff_user,
    two_students_and_inactive,
    copies,
):
    s1, s2, inactive = two_students_and_inactive
    c1, c2, c3, c_damaged = copies
    staff_client = _login(staff_user.login_id)

    # Inactive student refused
    assert (
        staff_client.post(
            "/api/rentals",
            {"student_id": inactive.id, "copy_id": c1.id},
            format="json",
        ).status_code
        == 400
    )

    # Damaged/unavailable copy refused
    assert (
        staff_client.post(
            "/api/rentals",
            {"student_id": s1.id, "copy_id": c_damaged.id},
            format="json",
        ).status_code
        == 400
    )

    # Issue first rental to s1
    expected_due = (timezone.now().date() + timedelta(days=15)).isoformat()
    r1 = staff_client.post(
        "/api/rentals",
        {"student_id": s1.id, "copy_id": c1.id},
        format="json",
    )
    assert r1.status_code == 201
    body = r1.json()
    assert body["due_date"] == expected_due
    assert body["daily_rate"] == "0.50"
    assert body["late_rate"] == "0.50"
    c1.refresh_from_db()
    assert c1.status == CopyStatus.RENTED

    # Already-rented copy refused for s2
    assert (
        staff_client.post(
            "/api/rentals",
            {"student_id": s2.id, "copy_id": c1.id},
            format="json",
        ).status_code
        == 400
    )

    # Second rental for s1 succeeds; third hits max_active=2
    r2 = staff_client.post(
        "/api/rentals",
        {"student_id": s1.id, "copy_id": c2.id},
        format="json",
    )
    assert r2.status_code == 201
    assert (
        staff_client.post(
            "/api/rentals",
            {"student_id": s1.id, "copy_id": c3.id},
            format="json",
        ).status_code
        == 400
    )

    # Issue third copy to s2
    r3 = staff_client.post(
        "/api/rentals",
        {"student_id": s2.id, "copy_id": c3.id},
        format="json",
    )
    assert r3.status_code == 201

    # Staff sees all 3 rentals
    all_resp = staff_client.get("/api/rentals")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 3

    # Student s1 cannot access staff rentals endpoints and sees ONLY own 2 rentals
    s1_client = _login(s1.login_id)
    assert s1_client.get("/api/rentals").status_code == 403
    assert (
        s1_client.post(
            "/api/rentals",
            {"student_id": s1.id, "copy_id": c3.id},
            format="json",
        ).status_code
        == 403
    )
    my_s1 = s1_client.get("/api/my/rentals")
    assert my_s1.status_code == 200
    assert len(my_s1.json()) == 2
    assert {row["copy_code"] for row in my_s1.json()} == {"DN-1", "DN-2"}

    # Student s2 sees ONLY own 1 rental
    s2_client = _login(s2.login_id)
    my_s2 = s2_client.get("/api/my/rentals")
    assert my_s2.status_code == 200
    assert len(my_s2.json()) == 1
    assert my_s2.json()[0]["copy_code"] == "DN-3"
