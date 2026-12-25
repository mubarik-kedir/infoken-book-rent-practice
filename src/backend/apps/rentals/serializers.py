"""Rentals and rate setting serializers."""

from decimal import Decimal
from typing import ClassVar

from rest_framework import serializers

from .models import RateSetting, Rental


class RateSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = RateSetting
        fields: ClassVar[list[str]] = [
            "id",
            "daily_rate",
            "late_rate",
            "loan_days",
            "max_extensions",
            "max_active",
            "effective_from",
        ]
        read_only_fields: ClassVar[list[str]] = ["id"]


class RateSettingCreateSerializer(serializers.Serializer):
    daily_rate = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )
    late_rate = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )
    loan_days = serializers.IntegerField(min_value=1, max_value=365)
    max_extensions = serializers.IntegerField(min_value=0, max_value=20)
    max_active = serializers.IntegerField(min_value=1, max_value=50)
    effective_from = serializers.DateTimeField(required=False, allow_null=True)


class RentalCreateSerializer(serializers.Serializer):
    student_id = serializers.IntegerField(min_value=1)
    copy_id = serializers.IntegerField(min_value=1)


class RentalSerializer(serializers.ModelSerializer):
    copy_code = serializers.CharField(source="copy.copy_code", read_only=True)
    book_id = serializers.IntegerField(source="copy.book_id", read_only=True)
    book_title = serializers.CharField(source="copy.book.title", read_only=True)
    student_login_id = serializers.CharField(source="student.login_id", read_only=True)
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    issued_by_login_id = serializers.CharField(source="issued_by.login_id", read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Rental
        fields: ClassVar[list[str]] = [
            "id",
            "copy",
            "copy_code",
            "book_id",
            "book_title",
            "student",
            "student_login_id",
            "student_name",
            "issued_by",
            "issued_by_login_id",
            "borrowed_at",
            "due_date",
            "returned_at",
            "daily_rate",
            "late_rate",
            "is_active",
            "is_overdue",
        ]
        read_only_fields: ClassVar[list[str]] = fields
