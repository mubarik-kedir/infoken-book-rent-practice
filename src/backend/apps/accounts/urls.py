"""Accounts URL routes."""

from django.urls import re_path

from .views import (
    ChangePasswordView,
    CsrfTokenView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
    StaffCreateView,
    StudentActivateView,
    StudentListCreateView,
    StudentUpdateView,
)

urlpatterns = [
    re_path(r"^auth/csrf/?$", CsrfTokenView.as_view(), name="auth-csrf"),
    re_path(r"^auth/me/?$", MeView.as_view(), name="auth-me"),
    re_path(r"^auth/register/?$", RegisterView.as_view(), name="auth-register"),
    re_path(r"^auth/login/?$", LoginView.as_view(), name="auth-login"),
    re_path(r"^auth/logout/?$", LogoutView.as_view(), name="auth-logout"),
    re_path(
        r"^auth/change-password/?$",
        ChangePasswordView.as_view(),
        name="auth-change-password",
    ),
    re_path(r"^students/?$", StudentListCreateView.as_view(), name="students-list-create"),
    re_path(
        r"^students/(?P<student_id>\d+)/?$",
        StudentUpdateView.as_view(),
        name="students-update",
    ),
    re_path(
        r"^students/(?P<student_id>\d+)/activate/?$",
        StudentActivateView.as_view(),
        name="students-activate",
    ),
    re_path(r"^staff/?$", StaffCreateView.as_view(), name="staff-create"),
]
