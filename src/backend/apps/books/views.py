"""Books API views (thin controllers delegating to services)."""

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsStaffOrAdmin

from . import services
from .serializers import (
    BookCopyCreateSerializer,
    BookCopySerializer,
    BookCopyUpdateSerializer,
    BookCreateSerializer,
    BookDetailSerializer,
    BookListSerializer,
    BookUpdateSerializer,
    CategoryCreateSerializer,
    CategorySerializer,
)


class BookPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


def _parse_optional_int(raw: str | None) -> int | None:
    if raw is None or raw.strip() == "":
        return None
    try:
        return int(raw.strip())
    except ValueError:
        return -1


@method_decorator(csrf_protect, name="dispatch")
class CategoryListCreateView(APIView):
    """List categories (all logged-in users) and create categories (staff/admin)."""

    permission_classes = (IsAuthenticated,)

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsStaffOrAdmin()]
        return [IsAuthenticated()]

    def get(self, request) -> Response:
        categories = services.list_categories()
        return Response(CategorySerializer(categories, many=True).data)

    def post(self, request) -> Response:
        serializer = CategoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            category = services.create_category(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class BookListCreateView(APIView):
    """Search books with pagination (all logged-in users) and create books (staff/admin)."""

    permission_classes = (IsAuthenticated,)

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsStaffOrAdmin()]
        return [IsAuthenticated()]

    def get(self, request) -> Response:
        search = request.query_params.get("search", "")
        raw_category = request.query_params.get("category")
        category_id = _parse_optional_int(raw_category)
        if category_id == -1:
            return Response(
                {"category": ["Category filter must be a valid integer ID."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        books = services.list_books(search=search, category_id=category_id)
        paginator = BookPagination()
        page = paginator.paginate_queryset(books, request, view=self)
        serializer = BookListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request) -> Response:
        serializer = BookCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            book = services.create_book(**serializer.validated_data)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookDetailSerializer(book).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class BookDetailUpdateView(APIView):
    """View book details and copies (all logged-in users) or edit book (staff/admin)."""

    permission_classes = (IsAuthenticated,)

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsStaffOrAdmin()]
        return [IsAuthenticated()]

    def get(self, request, book_id: int) -> Response:
        try:
            book = services.get_book_detail(book_id)
        except services.ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(BookDetailSerializer(book).data)

    def patch(self, request, book_id: int) -> Response:
        serializer = BookUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            book = services.update_book(book_id, serializer.validated_data)
        except services.ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookDetailSerializer(book).data)


@method_decorator(csrf_protect, name="dispatch")
class BookCopyCreateView(APIView):
    """Add a physical copy to a book (staff/admin only)."""

    permission_classes = (IsStaffOrAdmin,)

    def post(self, request, book_id: int) -> Response:
        serializer = BookCopyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            copy = services.add_book_copy(book_id=book_id, **serializer.validated_data)
        except services.ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookCopySerializer(copy).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class BookCopyUpdateView(APIView):
    """Edit a physical copy code or status (staff/admin only; cannot manually set 'rented')."""

    permission_classes = (IsStaffOrAdmin,)

    def patch(self, request, copy_id: int) -> Response:
        serializer = BookCopyUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            copy = services.update_book_copy(copy_id, serializer.validated_data)
        except services.ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except services.FieldValidationError as exc:
            return Response(exc.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookCopySerializer(copy).data)
