"""Rentals and rate setting services (business rules, transactions)."""

from datetime import datetime, timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.books.models import CopyStatus

from . import repositories
from .models import RateSetting, Rental


class RentalsServiceError(Exception):
    """Base domain error for rentals operations."""


class FieldValidationError(RentalsServiceError):
    """Raised when input violates a business rule on one or more fields."""

    def __init__(self, errors: dict[str, list[str]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


def get_rate_settings_overview() -> dict:
    now = timezone.now()
    return {
        "current": repositories.get_active_rate_setting(now),
        "history": repositories.list_rate_settings(),
    }


def create_rate_setting(
    *,
    daily_rate: Decimal,
    late_rate: Decimal,
    loan_days: int,
    max_extensions: int,
    max_active: int,
    effective_from: datetime | None = None,
) -> RateSetting:
    errors: dict[str, list[str]] = {}
    if daily_rate < Decimal(0):
        errors["daily_rate"] = ["Daily rate cannot be negative."]
    if late_rate < Decimal(0):
        errors["late_rate"] = ["Late rate cannot be negative."]
    if loan_days < 1:
        errors["loan_days"] = ["Loan days must be at least 1."]
    if max_extensions < 0:
        errors["max_extensions"] = ["Max extensions cannot be negative."]
    if max_active < 1:
        errors["max_active"] = ["Max active rentals must be at least 1."]
    if errors:
        raise FieldValidationError(errors)

    return repositories.create_rate_setting(
        daily_rate=daily_rate,
        late_rate=late_rate,
        loan_days=loan_days,
        max_extensions=max_extensions,
        max_active=max_active,
        effective_from=effective_from or timezone.now(),
    )


def create_rental(
    *,
    student_id: int,
    copy_id: int,
    issued_by: User,
    borrowed_at: datetime | None = None,
) -> Rental:
    """Issue a book copy to an active student in one locked transaction."""
    now = borrowed_at or timezone.now()

    try:
        with transaction.atomic():
            # Consistent lock order (student -> copy) avoids deadlocks under concurrency.
            student = repositories.get_user_for_update(student_id)
            if student is None or student.role != Role.STUDENT:
                raise FieldValidationError(
                    {"student_id": ["Selected student does not exist."]}
                )
            if not student.is_active:
                raise FieldValidationError(
                    {"student_id": ["Cannot issue a rental to an inactive student."]}
                )

            copy = repositories.get_copy_for_update(copy_id)
            if copy is None:
                raise FieldValidationError(
                    {"copy_id": ["Selected book copy does not exist."]}
                )
            if copy.status != CopyStatus.AVAILABLE:
                raise FieldValidationError(
                    {
                        "copy_id": [
                            f"Copy '{copy.copy_code}' is not available (status: {copy.status})."
                        ]
                    }
                )

            rate = repositories.get_active_rate_setting(now)
            if rate is None:
                raise FieldValidationError(
                    {"non_field_errors": ["No active rate setting is configured."]}
                )

            active_count = repositories.count_active_rentals_for_student(student.pk)
            if active_count >= rate.max_active:
                raise FieldValidationError(
                    {
                        "student_id": [
                            (
                                f"Student already has {active_count} active rental(s) "
                                f"(limit: {rate.max_active})."
                            )
                        ]
                    }
                )

            due_date = now.date() + timedelta(days=rate.loan_days)
            rental = repositories.create_rental(
                copy=copy,
                student=student,
                issued_by=issued_by,
                borrowed_at=now,
                due_date=due_date,
                daily_rate=rate.daily_rate,
                late_rate=rate.late_rate,
            )
            copy.status = CopyStatus.RENTED
            copy.save(update_fields=["status"])
    except IntegrityError as exc:
        raise FieldValidationError(
            {"copy_id": ["This copy already has an active rental."]}
        ) from exc

    return repositories.get_rental_by_id(rental.pk) or rental


def list_rentals(
    *,
    active: bool | None = None,
    student_id: int | None = None,
    search: str = "",
) -> QuerySet[Rental]:
    return repositories.list_rentals(
        active=active,
        student_id=student_id,
        search=search.strip(),
    )


def list_my_rentals(user: User) -> QuerySet[Rental]:
    return repositories.list_rentals_for_student(user.pk)
