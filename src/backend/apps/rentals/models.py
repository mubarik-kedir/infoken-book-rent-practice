"""Rentals and rate setting models."""

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class RateSetting(models.Model):
    """Configurable rental rates and limits (history preserved by effective_from)."""

    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    late_rate = models.DecimalField(max_digits=8, decimal_places=2)
    loan_days = models.PositiveSmallIntegerField()
    max_extensions = models.PositiveSmallIntegerField()
    max_active = models.PositiveSmallIntegerField()
    effective_from = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering: ClassVar[list[str]] = ["-effective_from", "-id"]

    def __str__(self) -> str:
        return (
            f"{self.daily_rate} ETB/day, late {self.late_rate} ETB/day, "
            f"{self.loan_days} days, max {self.max_active}"
        )


class Rental(models.Model):
    """A single book copy rental issued to a student."""

    copy = models.ForeignKey(
        "books.BookCopy",
        on_delete=models.PROTECT,
        related_name="rentals",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="rentals",
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="issued_rentals",
    )
    borrowed_at = models.DateTimeField(default=timezone.now)
    due_date = models.DateField()
    returned_at = models.DateTimeField(null=True, blank=True)
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    late_rate = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering: ClassVar[list[str]] = ["-borrowed_at", "-id"]
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["copy"],
                condition=Q(returned_at__isnull=True),
                name="unique_active_rental_per_copy",
            ),
        ]

    @property
    def is_active(self) -> bool:
        return self.returned_at is None

    @property
    def is_overdue(self) -> bool:
        return self.returned_at is None and self.due_date < timezone.now().date()

    def __str__(self) -> str:
        return f"{self.copy.copy_code} -> {self.student.login_id} (due {self.due_date})"
