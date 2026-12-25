"""Accounts serializers (input validation and safe output representation)."""

from typing import ClassVar

from rest_framework import serializers

from .models import StudentProfile, User


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields: ClassVar[list[str]] = ["university_id", "department", "year"]


class UserSerializer(serializers.ModelSerializer):
    student_profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields: ClassVar[list[str]] = [
            "id",
            "login_id",
            "full_name",
            "phone",
            "email",
            "role",
            "is_active",
            "date_joined",
            "student_profile",
        ]
        read_only_fields: ClassVar[list[str]] = fields

    def get_student_profile(self, obj: User) -> dict | None:
        try:
            profile = obj.student_profile
        except StudentProfile.DoesNotExist:
            return None
        return StudentProfileSerializer(profile).data


class RegisterSerializer(serializers.Serializer):
    university_id = serializers.CharField(max_length=100)
    login_id = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    full_name = serializers.CharField(max_length=255)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    department = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
        default="",
    )
    year = serializers.IntegerField(min_value=1, max_value=10, required=False, allow_null=True)


class LoginSerializer(serializers.Serializer):
    login_id = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class StudentCreateSerializer(RegisterSerializer):
    is_active = serializers.BooleanField(required=False, default=True)


class StudentUpdateSerializer(serializers.Serializer):
    university_id = serializers.CharField(max_length=100, required=False)
    login_id = serializers.CharField(max_length=150, required=False)
    full_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    department = serializers.CharField(max_length=150, required=False, allow_blank=True)
    year = serializers.IntegerField(min_value=1, max_value=10, required=False, allow_null=True)
    is_active = serializers.BooleanField(required=False)


class StaffCreateSerializer(serializers.Serializer):
    login_id = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    full_name = serializers.CharField(max_length=255)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    email = serializers.EmailField(required=False, allow_blank=True, default="")
