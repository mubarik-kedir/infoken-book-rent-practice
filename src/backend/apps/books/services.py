"""Books services (business rules, validation, transactions)."""

from django.db import IntegrityError, transaction
from django.db.models import QuerySet

from . import repositories
from .models import Book, BookCopy, Category, CopyStatus

MANUAL_COPY_STATUSES = {
    CopyStatus.AVAILABLE,
    CopyStatus.DAMAGED,
    CopyStatus.LOST,
}


class BooksServiceError(Exception):
    """Base domain error for books operations."""


class FieldValidationError(BooksServiceError):
    """Raised when input violates a business rule on one or more fields."""

    def __init__(self, errors: dict[str, list[str]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


class ResourceNotFoundError(BooksServiceError):
    """Raised when a requested book, category, or copy does not exist."""


def _normalize_author_names(raw_authors: list[str]) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for item in raw_authors:
        cleaned = item.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            names.append(cleaned)
    return names


def list_categories() -> QuerySet[Category]:
    return repositories.list_categories()


def create_category(*, name: str) -> Category:
    clean_name = name.strip()
    if not clean_name:
        raise FieldValidationError({"name": ["Category name is required."]})
    if repositories.category_name_exists(clean_name):
        raise FieldValidationError({"name": ["A category with this name already exists."]})
    try:
        return repositories.create_category(name=clean_name)
    except IntegrityError as exc:
        raise FieldValidationError(
            {"name": ["A category with this name already exists."]}
        ) from exc


def list_books(*, search: str = "", category_id: int | None = None) -> QuerySet[Book]:
    return repositories.list_books(search=search.strip(), category_id=category_id)


def get_book_detail(book_id: int) -> Book:
    book = repositories.get_book_by_id(book_id)
    if book is None:
        raise ResourceNotFoundError("Book not found.")
    return book


def create_book(
    *,
    title: str,
    category_id: int,
    isbn: str = "",
    publisher: str = "",
    publication_year: int | None = None,
    authors: list[str] | None = None,
) -> Book:
    clean_title = title.strip()
    if not clean_title:
        raise FieldValidationError({"title": ["Title is required."]})

    category = repositories.get_category_by_id(category_id)
    if category is None:
        raise FieldValidationError({"category_id": ["Selected category does not exist."]})

    author_names = _normalize_author_names(authors or [])

    with transaction.atomic():
        book = repositories.create_book(
            title=clean_title,
            isbn=isbn.strip(),
            category=category,
            publisher=publisher.strip(),
            publication_year=publication_year,
        )
        if author_names:
            author_objs = [repositories.get_or_create_author(name) for name in author_names]
            repositories.replace_book_authors(book, author_objs)

    return repositories.get_book_by_id(book.pk) or book


def update_book(book_id: int, data: dict) -> Book:
    book = repositories.get_book_by_id(book_id)
    if book is None:
        raise ResourceNotFoundError("Book not found.")

    update_fields: list[str] = []
    if "title" in data:
        clean_title = data["title"].strip()
        if not clean_title:
            raise FieldValidationError({"title": ["Title cannot be empty."]})
        book.title = clean_title
        update_fields.append("title")

    if "category_id" in data:
        category = repositories.get_category_by_id(data["category_id"])
        if category is None:
            raise FieldValidationError({"category_id": ["Selected category does not exist."]})
        book.category = category
        update_fields.append("category")

    if "isbn" in data:
        book.isbn = data["isbn"].strip()
        update_fields.append("isbn")

    if "publisher" in data:
        book.publisher = data["publisher"].strip()
        update_fields.append("publisher")

    if "publication_year" in data:
        book.publication_year = data["publication_year"]
        update_fields.append("publication_year")

    with transaction.atomic():
        if update_fields:
            repositories.save_book(book, update_fields=update_fields)
        if "authors" in data:
            author_names = _normalize_author_names(data["authors"])
            author_objs = [repositories.get_or_create_author(name) for name in author_names]
            repositories.replace_book_authors(book, author_objs)

    return repositories.get_book_by_id(book_id) or book


def _validate_manual_status(new_status: str) -> None:
    if new_status == CopyStatus.RENTED:
        raise FieldValidationError(
            {"status": ["Cannot manually set a copy status to 'rented'."]}
        )
    if new_status not in MANUAL_COPY_STATUSES:
        raise FieldValidationError({"status": ["Invalid copy status."]})


def add_book_copy(
    *,
    book_id: int,
    copy_code: str,
    status: str = CopyStatus.AVAILABLE,
) -> BookCopy:
    book = repositories.get_book_by_id(book_id)
    if book is None:
        raise ResourceNotFoundError("Book not found.")

    clean_code = copy_code.strip()
    errors: dict[str, list[str]] = {}
    if not clean_code:
        errors["copy_code"] = ["Copy code is required."]
    elif repositories.copy_code_exists(clean_code):
        errors["copy_code"] = ["A copy with this copy code already exists."]
    if errors:
        raise FieldValidationError(errors)

    _validate_manual_status(status)

    try:
        return repositories.create_book_copy(book=book, copy_code=clean_code, status=status)
    except IntegrityError as exc:
        raise FieldValidationError(
            {"copy_code": ["A copy with this copy code already exists."]}
        ) from exc


def update_book_copy(copy_id: int, data: dict) -> BookCopy:
    copy = repositories.get_book_copy_by_id(copy_id)
    if copy is None:
        raise ResourceNotFoundError("Book copy not found.")

    update_fields: list[str] = []
    if "copy_code" in data:
        clean_code = data["copy_code"].strip()
        if not clean_code:
            raise FieldValidationError({"copy_code": ["Copy code cannot be empty."]})
        if repositories.copy_code_exists(clean_code, exclude_copy_id=copy.pk):
            raise FieldValidationError(
                {"copy_code": ["A copy with this copy code already exists."]}
            )
        copy.copy_code = clean_code
        update_fields.append("copy_code")

    if "status" in data:
        new_status = data["status"]
        _validate_manual_status(new_status)
        if copy.status == CopyStatus.RENTED:
            raise FieldValidationError(
                {"status": ["Cannot manually change status of a rented copy."]}
            )
        copy.status = new_status
        update_fields.append("status")

    if not update_fields:
        return copy

    try:
        return repositories.save_book_copy(copy, update_fields=update_fields)
    except IntegrityError as exc:
        raise FieldValidationError(
            {"copy_code": ["A copy with this copy code already exists."]}
        ) from exc
