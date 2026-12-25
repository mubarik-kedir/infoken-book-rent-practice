"""Rentals repositories (Django ORM queries only)."""

from datetime import date, datetime
from decimal import Decimal

from django.db.models import Q, QuerySet

from apps.accounts.models import User
from apps.books.models import BookCopy

from .models import RateSetting, Rental


def get_active_rate_setting(at_time: datetime) -> RateSetting | None:
    return (
        RateSetting.objects.filter(effective_from__lte=at_time)
        .order_by("-effective_from", "-id")
        .first()
    )


def list_rate_settings() -> QuerySet[RateSetting]:
    return RateSetting.objects.all().order_by("-effective_from", "-id")


def create_rate_setting(
    *,
    daily_rate: Decimal,
    late_rate: Decimal,
    loan_days: int,
    max_extensions: int,
    max_active: int,
    effective_from: datetime,
) -> RateSetting:
    return RateSetting.objects.create(
        daily_rate=daily_rate,
        late_rate=late_rate,
        loan_days=loan_days,
        max_extensions=max_extensions,
        max_active=max_active,
        effective_from=effective_from,
    )


def get_user_for_update(user_id: int) -> User | None:
    return User.objects.select_for_update().filter(pk=user_id).first()


def get_copy_for_update(copy_id: int) -> BookCopy | None:
    return (
        BookCopy.objects.select_for_update()
        .select_related("book")
        .filter(pk=copy_id)
        .first()
    )


def count_active_rentals_for_student(student_id: int) -> int:
    return Rental.objects.filter(student_id=student_id, returned_at__isnull=True).count()


def create_rental(
    *,
    copy: BookCopy,
    student: User,
    issued_by: User,
    borrowed_at: datetime,
    due_date: date,
    daily_rate: Decimal,
    late_rate: Decimal,
) -> Rental:
    return Rental.objects.create(
        copy=copy,
        student=student,
        issued_by=issued_by,
        borrowed_at=borrowed_at,
        due_date=due_date,
        daily_rate=daily_rate,
        late_rate=late_rate,
    )


def _with_related(qs: QuerySet[Rental]) -> QuerySet[Rental]:
    return qs.select_related(
        "copy",
        "copy__book",
        "student",
        "student__student_profile",
        "issued_by",
    )


def get_rental_by_id(rental_id: int) -> Rental | None:
    return _with_related(Rental.objects.filter(pk=rental_id)).first()


def list_rentals(
    *,
    active: bool | None = None,
    student_id: int | None = None,
    search: str = "",
) -> QuerySet[Rental]:
    qs = _with_related(Rental.objects.all())
    if active is True:
        qs = qs.filter(returned_at__isnull=True)
    elif active is False:
        qs = qs.filter(returned_at__isnull=False)
    if student_id is not None:
        qs = qs.filter(student_id=student_id)
    if search:
        qs = qs.filter(
            Q(copy__copy_code__icontains=search)
            | Q(copy__book__title__icontains=search)
            | Q(student__login_id__icontains=search)
            | Q(student__full_name__icontains=search)
        )
    return qs.order_by("-borrowed_at", "-id")


def list_rentals_for_student(student_id: int) -> QuerySet[Rental]:
    return _with_related(Rental.objects.filter(student_id=student_id)).order_by(
        "-borrowed_at",
        "-id",
    )
