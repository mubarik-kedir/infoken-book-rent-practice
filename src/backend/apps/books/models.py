"""Books models (3NF: Category, Author, Book, BookAuthor, BookCopy)."""

from typing import ClassVar

from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return self.name


class Author(models.Model):
    name = models.CharField(max_length=200, unique=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    isbn = models.CharField(max_length=32, blank=True, db_index=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="books",
    )
    publisher = models.CharField(max_length=200, blank=True)
    publication_year = models.PositiveSmallIntegerField(null=True, blank=True)
    authors = models.ManyToManyField(
        Author,
        through="BookAuthor",
        related_name="books",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["title", "id"]

    def __str__(self) -> str:
        return self.title


class BookAuthor(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="book_authors",
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="author_books",
    )

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["book", "author"],
                name="unique_book_author",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.book.title} - {self.author.name}"


class CopyStatus(models.TextChoices):
    AVAILABLE = "available", "Available"
    RENTED = "rented", "Rented"
    DAMAGED = "damaged", "Damaged"
    LOST = "lost", "Lost"


class BookCopy(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="copies",
    )
    copy_code = models.CharField(max_length=100, unique=True)
    status = models.CharField(
        max_length=16,
        choices=CopyStatus.choices,
        default=CopyStatus.AVAILABLE,
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["copy_code"]
        verbose_name_plural = "book copies"

    def __str__(self) -> str:
        return f"{self.copy_code} ({self.status})"
