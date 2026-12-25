"""Unit tests for books service logic."""

import pytest
from apps.books import services
from apps.books.models import BookCopy, CopyStatus


@pytest.mark.django_db
def test_duplicate_copy_code_is_rejected():
    category = services.create_category(name="Computer Science")
    book = services.create_book(
        title="Clean Code",
        category_id=category.id,
        isbn="9780132350884",
        authors=["Robert C. Martin", "robert c. martin"],
    )
    assert book.authors.count() == 1

    services.add_book_copy(book_id=book.id, copy_code="CC-001", status=CopyStatus.AVAILABLE)

    with pytest.raises(services.FieldValidationError) as exc_info:
        services.add_book_copy(book_id=book.id, copy_code="CC-001", status=CopyStatus.AVAILABLE)

    assert "copy_code" in exc_info.value.errors


@pytest.mark.django_db
def test_cannot_manually_set_copy_to_rented():
    category = services.create_category(name="Engineering")
    book = services.create_book(title="Algorithms", category_id=category.id)

    with pytest.raises(services.FieldValidationError) as create_exc:
        services.add_book_copy(book_id=book.id, copy_code="ALG-001", status=CopyStatus.RENTED)
    assert "status" in create_exc.value.errors

    copy = services.add_book_copy(
        book_id=book.id,
        copy_code="ALG-001",
        status=CopyStatus.AVAILABLE,
    )
    with pytest.raises(services.FieldValidationError) as update_exc:
        services.update_book_copy(copy.id, {"status": CopyStatus.RENTED})
    assert "status" in update_exc.value.errors

    # Also block manually changing away from an already-rented copy
    BookCopy.objects.filter(pk=copy.id).update(status=CopyStatus.RENTED)
    with pytest.raises(services.FieldValidationError) as locked_exc:
        services.update_book_copy(copy.id, {"status": CopyStatus.AVAILABLE})
    assert "status" in locked_exc.value.errors


@pytest.mark.django_db
def test_availability_count_excludes_non_available_copies():
    category = services.create_category(name="Math")
    book = services.create_book(
        title="Calculus",
        category_id=category.id,
        authors=["Author One", "Author Two"],
    )
    services.add_book_copy(book_id=book.id, copy_code="CAL-1", status=CopyStatus.AVAILABLE)
    services.add_book_copy(book_id=book.id, copy_code="CAL-2", status=CopyStatus.AVAILABLE)
    services.add_book_copy(book_id=book.id, copy_code="CAL-3", status=CopyStatus.DAMAGED)
    services.add_book_copy(book_id=book.id, copy_code="CAL-4", status=CopyStatus.LOST)
    rented = services.add_book_copy(book_id=book.id, copy_code="CAL-5", status=CopyStatus.AVAILABLE)
    BookCopy.objects.filter(pk=rented.id).update(status=CopyStatus.RENTED)

    detail = services.get_book_detail(book.id)
    assert detail.total_copies == 5
    assert detail.available_copies == 2
