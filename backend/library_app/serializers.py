from rest_framework import serializers
from django.utils import timezone
from .models import Book, Member, BorrowRecord


class BookSerializer(serializers.ModelSerializer):
    is_available = serializers.ReadOnlyField()

    class Meta:
        model = Book
        fields = ["id", "title", "author", "isbn", "category",
                  "description", "total_copies", "available_copies",
                  "is_available", "date_added", "updated_at"]
        read_only_fields = ["id", "date_added", "updated_at"]


class MemberSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Member
        fields = ["id", "first_name", "last_name", "full_name", "email",
                  "phone", "membership_type", "membership_status",
                  "registration_date", "updated_at"]
        read_only_fields = ["id", "full_name", "registration_date", "updated_at"]


class BookLiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "author", "is_available", "available_copies"]


class MemberLiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Member
        fields = ["id", "full_name", "email", "membership_type"]


class BorrowRecordSerializer(serializers.ModelSerializer):
    book_detail = BookLiteSerializer(source="book", read_only=True)
    member_detail = MemberLiteSerializer(source="member", read_only=True)
    is_overdue = serializers.ReadOnlyField()

    book = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), write_only=True
    )
    member = serializers.PrimaryKeyRelatedField(
        queryset=Member.objects.all(), write_only=True
    )

    class Meta:
        model = BorrowRecord
        fields = ["id", "member", "book",
                  "member_detail", "book_detail",
                  "borrow_date", "due_date", "return_date",
                  "status", "is_overdue", "notes"]
        read_only_fields = ["id", "borrow_date", "status", "is_overdue"]

    def validate_book(self, book):
        if book.available_copies <= 0:
            raise serializers.ValidationError("No available copies.")
        return book

    def validate_due_date(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Due date must be future.")
        return value


class ReturnBookSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True) 