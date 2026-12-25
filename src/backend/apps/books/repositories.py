"""Books repositories (Django ORM queries only)."""

from django.db.models import Count, Q, QuerySet

from .models import Author, Book, BookAuthor, BookCopy, Category, CopyStatus


def list_categories() -> QuerySet[Category]:
    return Category.objects.all().order_by("name")


def get_category_by_id(category_id: int) -> Category | None:
    return Category.objects.filter(pk=category_id).first()


def category_name_exists(name: str) -> bool:
    return Category.objects.filter(name__iexact=name).exists()


def create_category(*, name: str) -> Category:
    return Category.objects.create(name=name)


def get_or_create_author(name: str) -> Author:
    existing = Author.objects.filter(name__iexact=name).first()
    if existing is not None:
        return existing
    return Author.objects.create(name=name)


def _with_copy_counts(qs: QuerySet[Book]) -> QuerySet[Book]:
    return qs.annotate(
        total_copies=Count("copies", distinct=True),
        available_copies=Count(
            "copies",
            filter=Q(copies__status=CopyStatus.AVAILABLE),
            distinct=True,
        ),
    )


def list_books(*, search: str = "", category_id: int | None = None) -> QuerySet[Book]:
    qs = Book.objects.select_related("category").prefetch_related("authors")
    if search:
        qs = qs.filter(
            Q(title__icontains=search)
            | Q(isbn__icontains=search)
            | Q(category__name__icontains=search)
            | Q(authors__name__icontains=search)
        )
    if category_id is not None:
        qs = qs.filter(category_id=category_id)
    return _with_copy_counts(qs).distinct().order_by("title", "id")


def get_book_by_id(book_id: int) -> Book | None:
    qs = (
        Book.objects.select_related("category")
        .prefetch_related("authors", "copies")
        .filter(pk=book_id)
    )
    return _with_copy_counts(qs).first()


def create_book(
    *,
    title: str,
    isbn: str,
    category: Category,
    publisher: str,
    publication_year: int | None,
) -> Book:
    return Book.objects.create(
        title=title,
        isbn=isbn,
        category=category,
        publisher=publisher,
        publication_year=publication_year,
    )


def save_book(book: Book, update_fields: list[str] | None = None) -> Book:
    if update_fields is not None:
        book.save(update_fields=update_fields)
    else:
        book.save()
    return book


def replace_book_authors(book: Book, authors: list[Author]) -> None:
    BookAuthor.objects.filter(book=book).delete()
    BookAuthor.objects.bulk_create(
        [BookAuthor(book=book, author=author) for author in authors]
    )


def copy_code_exists(copy_code: str, exclude_copy_id: int | None = None) -> bool:
    qs = BookCopy.objects.filter(copy_code=copy_code)
    if exclude_copy_id is not None:
        qs = qs.exclude(pk=exclude_copy_id)
    return qs.exists()


def create_book_copy(*, book: Book, copy_code: str, status: str) -> BookCopy:
    return BookCopy.objects.create(book=book, copy_code=copy_code, status=status)


def get_book_copy_by_id(copy_id: int) -> BookCopy | None:
    return BookCopy.objects.select_related("book").filter(pk=copy_id).first()


def save_book_copy(copy: BookCopy, update_fields: list[str] | None = None) -> BookCopy:
    if update_fields is not None:
        copy.save(update_fields=update_fields)
    else:
        copy.save()
    return copy
