"""Unit tests for borrowing and RateSetting service logic."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from apps.accounts import services as accounts_services
from apps.books import services as books_services
from apps.books.models import BookCopy, CopyStatus
from apps.rentals import services as rentals_services
from apps.rentals.models import RateSetting, Rental
from django.db import IntegrityError

STRONG_PASSWORD = "Library!Pass2026"


@pytest.fixture
def staff_user(db):
    from apps.accounts.models import Role, User

    return User.objects.create_user(
        login_id="staff/rent",
        password=STRONG_PASSWORD,
        full_name="Rental Staff",
        role=Role.STAFF,
        is_active=True,
    )


@pytest.fixture
def book_with_copies(db):
    cat = books_services.create_category(name="CS")
    book = books_services.create_book(title="OS Concepts", category_id=cat.id)
    c1 = books_services.add_book_copy(book_id=book.id, copy_code="OS-1")
    c2 = books_services.add_book_copy(book_id=book.id, copy_code="OS-2")
    c3 = books_services.add_book_copy(book_id=book.id, copy_code="OS-3")
    return book, [c1, c2, c3]


@pytest.mark.django_db
def test_default_rate_setting_seeded():
    rate = RateSetting.objects.first()
    assert rate is not None
    assert rate.daily_rate == Decimal("0.50")
    assert rate.late_rate == Decimal("0.50")
    assert rate.loan_days == 15
    assert rate.max_extensions == 1
    assert rate.max_active == 2


@pytest.mark.django_db
def test_borrow_calculates_due_date_saves_rates_and_marks_copy_rented(staff_user, book_with_copies):
    _, copies = book_with_copies
    student = accounts_services.create_student_by_staff(
        university_id="UGR/6001/16",
        full_name="Student One",
        password=STRONG_PASSWORD,
        is_active=True,
    )
    borrow_time = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    RateSetting.objects.update(effective_from=borrow_time - timedelta(days=1))

    rental = rentals_services.create_rental(
        student_id=student.id,
        copy_id=copies[0].id,
        issued_by=staff_user,
        borrowed_at=borrow_time,
    )

    assert rental.due_date == borrow_time.date() + timedelta(days=15)
    assert rental.daily_rate == Decimal("0.50")
    assert rental.late_rate == Decimal("0.50")
    copies[0].refresh_from_db()
    assert copies[0].status == CopyStatus.RENTED

    # Changing rate setting later must not alter existing rental snapshot
    rentals_services.create_rate_setting(
        daily_rate=Decimal("1.25"),
        late_rate=Decimal("2.00"),
        loan_days=10,
        max_extensions=1,
        max_active=2,
        effective_from=borrow_time + timedelta(days=1),
    )
    rental.refresh_from_db()
    assert rental.daily_rate == Decimal("0.50")
    assert rental.late_rate == Decimal("0.50")


@pytest.mark.django_db
def test_borrow_refusals_and_db_unique_active_constraint(staff_user, book_with_copies):
    _, copies = book_with_copies
    inactive_student = accounts_services.register_student(
        university_id="UGR/6002/16",
        full_name="Inactive Student",
        password=STRONG_PASSWORD,
    )
    active_student = accounts_services.create_student_by_staff(
        university_id="UGR/6003/16",
        full_name="Active Student",
        password=STRONG_PASSWORD,
        is_active=True,
    )

    # Inactive student refused
    with pytest.raises(rentals_services.FieldValidationError) as inactive_exc:
        rentals_services.create_rental(
            student_id=inactive_student.id,
            copy_id=copies[0].id,
            issued_by=staff_user,
        )
    assert "student_id" in inactive_exc.value.errors

    # Damaged copy refused
    books_services.update_book_copy(copies[2].id, {"status": CopyStatus.DAMAGED})
    with pytest.raises(rentals_services.FieldValidationError) as damaged_exc:
        rentals_services.create_rental(
            student_id=active_student.id,
            copy_id=copies[2].id,
            issued_by=staff_user,
        )
    assert "copy_id" in damaged_exc.value.errors

    # Borrow 2 copies (hits default max_active=2)
    r1 = rentals_services.create_rental(
        student_id=active_student.id,
        copy_id=copies[0].id,
        issued_by=staff_user,
    )
    rentals_services.create_rental(
        student_id=active_student.id,
        copy_id=copies[1].id,
        issued_by=staff_user,
    )

    # Third borrow refused at max_active limit
    c4 = books_services.add_book_copy(book_id=copies[0].book_id, copy_code="OS-4")
    with pytest.raises(rentals_services.FieldValidationError) as limit_exc:
        rentals_services.create_rental(
            student_id=active_student.id,
            copy_id=c4.id,
            issued_by=staff_user,
        )
    assert "student_id" in limit_exc.value.errors

    # Already-rented copy refused via service
    other_student = accounts_services.create_student_by_staff(
        university_id="UGR/6004/16",
        full_name="Other Student",
        password=STRONG_PASSWORD,
        is_active=True,
    )
    with pytest.raises(rentals_services.FieldValidationError) as rented_exc:
        rentals_services.create_rental(
            student_id=other_student.id,
            copy_id=copies[0].id,
            issued_by=staff_user,
        )
    assert "copy_id" in rented_exc.value.errors

    # Database constraint enforces one active rental per copy even bypassing service layer
    with pytest.raises(IntegrityError):
        Rental.objects.create(
            copy=BookCopy.objects.get(pk=r1.copy_id),
            student=other_student,
            issued_by=staff_user,
            due_date=r1.due_date,
            daily_rate=Decimal("0.50"),
            late_rate=Decimal("0.50"),
        )
