"""Integration tests for books, categories, authors, and copies API endpoints."""

import pytest
from apps.accounts.models import Role, User
from apps.books.models import BookCopy, CopyStatus
from rest_framework.test import APIClient

STRONG_PASSWORD = "Library!Pass2026"


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        login_id="staff/books",
        password=STRONG_PASSWORD,
        full_name="Books Staff",
        role=Role.STAFF,
        is_active=True,
    )


@pytest.fixture
def student_user(db):
    return User.objects.create_user(
        login_id="UGR/4000/16",
        password=STRONG_PASSWORD,
        full_name="Student Reader",
        role=Role.STUDENT,
        is_active=True,
    )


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
def test_staff_manages_categories_books_and_copies_with_availability_count(staff_user):
    client = _login(staff_user.login_id)

    cat_resp = client.post("/api/categories", {"name": "Software"}, format="json")
    assert cat_resp.status_code == 201
    category_id = cat_resp.json()["id"]

    # Duplicate category name (case-insensitive) rejected
    dup_cat = client.post("/api/categories", {"name": "software"}, format="json")
    assert dup_cat.status_code == 400

    # Create book with multiple authors
    book_resp = client.post(
        "/api/books",
        {
            "title": "Design Patterns",
            "category_id": category_id,
            "isbn": "9780201633610",
            "publisher": "Addison-Wesley",
            "publication_year": 1994,
            "authors": ["Erich Gamma", "Richard Helm"],
        },
        format="json",
    )
    assert book_resp.status_code == 201
    book_id = book_resp.json()["id"]

    # Add copies
    c1 = client.post(
        f"/api/books/{book_id}/copies",
        {"copy_code": "DP-001", "status": "available"},
        format="json",
    )
    assert c1.status_code == 201
    c2 = client.post(
        f"/api/books/{book_id}/copies",
        {"copy_code": "DP-002", "status": "damaged"},
        format="json",
    )
    assert c2.status_code == 201
    c3 = client.post(
        f"/api/books/{book_id}/copies",
        {"copy_code": "DP-003", "status": "lost"},
        format="json",
    )
    assert c3.status_code == 201

    # Duplicate copy code rejected
    dup_copy = client.post(
        f"/api/books/{book_id}/copies",
        {"copy_code": "DP-001", "status": "available"},
        format="json",
    )
    assert dup_copy.status_code == 400
    assert "copy_code" in dup_copy.json()

    # Cannot manually create or update a copy to "rented"
    rented_create = client.post(
        f"/api/books/{book_id}/copies",
        {"copy_code": "DP-004", "status": "rented"},
        format="json",
    )
    assert rented_create.status_code == 400
    assert "status" in rented_create.json()

    rented_patch = client.patch(
        f"/api/copies/{c1.json()['id']}",
        {"status": "rented"},
        format="json",
    )
    assert rented_patch.status_code == 400
    assert "status" in rented_patch.json()

    # Check availability count
    detail = client.get(f"/api/books/{book_id}")
    assert detail.status_code == 200
    assert detail.json()["total_copies"] == 3
    assert detail.json()["available_copies"] == 1

    # Mark copy as rented in DB (simulating rental module) and verify count drops & manual edit blocked
    BookCopy.objects.filter(pk=c1.json()["id"]).update(status=CopyStatus.RENTED)
    detail_after = client.get(f"/api/books/{book_id}")
    assert detail_after.json()["available_copies"] == 0
    blocked_edit = client.patch(
        f"/api/copies/{c1.json()['id']}",
        {"status": "available"},
        format="json",
    )
    assert blocked_edit.status_code == 400


@pytest.mark.django_db
def test_student_can_search_and_view_but_cannot_edit(staff_user, student_user):
    staff = _login(staff_user.login_id)
    cat_a = staff.post("/api/categories", {"name": "Physics"}, format="json").json()
    cat_b = staff.post("/api/categories", {"name": "History"}, format="json").json()

    book = staff.post(
        "/api/books",
        {
            "title": "Modern Physics",
            "category_id": cat_a["id"],
            "isbn": "1112223334445",
            "authors": ["Albert Einstein", "Niels Bohr"],
        },
        format="json",
    ).json()
    copy = staff.post(
        f"/api/books/{book['id']}/copies",
        {"copy_code": "PHY-01", "status": "available"},
        format="json",
    ).json()
    staff.post(
        "/api/books",
        {
            "title": "World History",
            "category_id": cat_b["id"],
            "isbn": "9998887776665",
            "authors": ["Herodotus"],
        },
        format="json",
    )

    student = _login(student_user.login_id)

    # Search by title, author, ISBN, category (no duplicates even with 2 authors)
    for term in ("Physics", "Bohr", "111222333", "physics"):
        resp = student.get("/api/books", {"search": term})
        assert resp.status_code == 200
        assert resp.json()["count"] == 1
        assert resp.json()["results"][0]["title"] == "Modern Physics"
        assert resp.json()["results"][0]["available_copies"] == 1

    # Pagination
    paged = student.get("/api/books", {"page": 1, "page_size": 1})
    assert paged.status_code == 200
    assert paged.json()["count"] == 2
    assert len(paged.json()["results"]) == 1
    assert paged.json()["next"] is not None

    # Book detail allowed
    assert student.get(f"/api/books/{book['id']}").status_code == 200
    assert student.get("/api/categories").status_code == 200

    # Student cannot create or edit categories, books, or copies
    assert student.post("/api/categories", {"name": "Art"}, format="json").status_code == 403
    assert (
        student.post(
            "/api/books",
            {"title": "Illegal", "category_id": cat_a["id"]},
            format="json",
        ).status_code
        == 403
    )
    assert (
        student.patch(
            f"/api/books/{book['id']}",
            {"title": "Changed"},
            format="json",
        ).status_code
        == 403
    )
    assert (
        student.post(
            f"/api/books/{book['id']}/copies",
            {"copy_code": "PHY-99", "status": "available"},
            format="json",
        ).status_code
        == 403
    )
    assert (
        student.patch(
            f"/api/copies/{copy['id']}",
            {"status": "lost"},
            format="json",
        ).status_code
        == 403
    )
