"""Books serializers (input validation and response representation)."""

from typing import ClassVar

from rest_framework import serializers

from .models import Author, Book, BookCopy, Category, CopyStatus


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields: ClassVar[list[str]] = ["id", "name"]
        read_only_fields: ClassVar[list[str]] = ["id"]


class CategoryCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields: ClassVar[list[str]] = ["id", "name"]
        read_only_fields: ClassVar[list[str]] = fields


class BookCopySerializer(serializers.ModelSerializer):
    class Meta:
        model = BookCopy
        fields: ClassVar[list[str]] = ["id", "book", "copy_code", "status"]
        read_only_fields: ClassVar[list[str]] = fields


class BookListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    authors = AuthorSerializer(many=True, read_only=True)
    total_copies = serializers.IntegerField(read_only=True, default=0)
    available_copies = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Book
        fields: ClassVar[list[str]] = [
            "id",
            "title",
            "isbn",
            "category",
            "authors",
            "publisher",
            "publication_year",
            "total_copies",
            "available_copies",
        ]
        read_only_fields: ClassVar[list[str]] = fields


class BookDetailSerializer(BookListSerializer):
    copies = BookCopySerializer(many=True, read_only=True)

    class Meta(BookListSerializer.Meta):
        fields: ClassVar[list[str]] = [*BookListSerializer.Meta.fields, "copies"]
        read_only_fields: ClassVar[list[str]] = fields


class BookCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    isbn = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    category_id = serializers.IntegerField(min_value=1)
    publisher = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True,
        default="",
    )
    publication_year = serializers.IntegerField(
        min_value=1400,
        max_value=2100,
        required=False,
        allow_null=True,
    )
    authors = serializers.ListField(
        child=serializers.CharField(max_length=200, allow_blank=True),
        required=False,
        default=list,
    )


class BookUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False)
    isbn = serializers.CharField(max_length=32, required=False, allow_blank=True)
    category_id = serializers.IntegerField(min_value=1, required=False)
    publisher = serializers.CharField(max_length=200, required=False, allow_blank=True)
    publication_year = serializers.IntegerField(
        min_value=1400,
        max_value=2100,
        required=False,
        allow_null=True,
    )
    authors = serializers.ListField(
        child=serializers.CharField(max_length=200, allow_blank=True),
        required=False,
    )


class BookCopyCreateSerializer(serializers.Serializer):
    copy_code = serializers.CharField(max_length=100)
    status = serializers.ChoiceField(
        choices=CopyStatus.choices,
        required=False,
        default=CopyStatus.AVAILABLE,
    )


class BookCopyUpdateSerializer(serializers.Serializer):
    copy_code = serializers.CharField(max_length=100, required=False)
    status = serializers.ChoiceField(choices=CopyStatus.choices, required=False)
