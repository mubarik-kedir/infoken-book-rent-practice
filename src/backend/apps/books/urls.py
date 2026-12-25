"""Books URL routes."""

from django.urls import re_path

from .views import (
    BookCopyCreateView,
    BookCopyUpdateView,
    BookDetailUpdateView,
    BookListCreateView,
    CategoryListCreateView,
)

urlpatterns = [
    re_path(r"^categories/?$", CategoryListCreateView.as_view(), name="categories-list-create"),
    re_path(r"^books/?$", BookListCreateView.as_view(), name="books-list-create"),
    re_path(r"^books/(?P<book_id>\d+)/?$", BookDetailUpdateView.as_view(), name="books-detail"),
    re_path(
        r"^books/(?P<book_id>\d+)/copies/?$",
        BookCopyCreateView.as_view(),
        name="books-copies-create",
    ),
    re_path(r"^copies/(?P<copy_id>\d+)/?$", BookCopyUpdateView.as_view(), name="copies-update"),
]
