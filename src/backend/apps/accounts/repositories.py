"""Accounts repositories (Django ORM queries only)."""

from django.db.models import Q, QuerySet

from .models import Role, StudentProfile, User


def get_user_by_login_id(login_id: str) -> User | None:
    return User.objects.select_related("student_profile").filter(login_id=login_id).first()


def login_id_exists(login_id: str, exclude_user_id: int | None = None) -> bool:
    qs = User.objects.filter(login_id=login_id)
    if exclude_user_id is not None:
        qs = qs.exclude(pk=exclude_user_id)
    return qs.exists()


def university_id_exists(university_id: str, exclude_user_id: int | None = None) -> bool:
    qs = StudentProfile.objects.filter(university_id=university_id)
    if exclude_user_id is not None:
        qs = qs.exclude(user_id=exclude_user_id)
    return qs.exists()


def create_user(
    *,
    login_id: str,
    password: str,
    full_name: str,
    phone: str,
    email: str,
    role: str,
    is_active: bool,
    is_staff: bool = False,
) -> User:
    return User.objects.create_user(
        login_id=login_id,
        password=password,
        full_name=full_name,
        phone=phone,
        email=email,
        role=role,
        is_active=is_active,
        is_staff=is_staff,
    )


def create_student_profile(
    *,
    user: User,
    university_id: str,
    department: str,
    year: int | None,
) -> StudentProfile:
    return StudentProfile.objects.create(
        user=user,
        university_id=university_id,
        department=department,
        year=year,
    )


def list_students(*, search: str = "", is_active: bool | None = None) -> QuerySet[User]:
    qs = (
        User.objects.select_related("student_profile")
        .filter(role=Role.STUDENT)
        .order_by("-date_joined", "login_id")
    )
    if search:
        qs = qs.filter(
            Q(login_id__icontains=search)
            | Q(full_name__icontains=search)
            | Q(email__icontains=search)
            | Q(phone__icontains=search)
            | Q(student_profile__university_id__icontains=search)
            | Q(student_profile__department__icontains=search)
        )
    if is_active is not None:
        qs = qs.filter(is_active=is_active)
    return qs


def get_student_by_id(student_id: int) -> User | None:
    return (
        User.objects.select_related("student_profile")
        .filter(pk=student_id, role=Role.STUDENT)
        .first()
    )


def save_user(user: User, update_fields: list[str] | None = None) -> User:
    if update_fields is not None:
        user.save(update_fields=update_fields)
    else:
        user.save()
    return user


def save_student_profile(
    profile: StudentProfile,
    update_fields: list[str] | None = None,
) -> StudentProfile:
    if update_fields is not None:
        profile.save(update_fields=update_fields)
    else:
        profile.save()
    return profile
