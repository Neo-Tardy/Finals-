from django.contrib import admin
from .models import Book, Member, BorrowRecord

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display  = ("title", "author", "category",
                     "total_copies", "available_copies")
    search_fields = ("title", "author", "isbn")
    list_filter   = ("category",)

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display  = ("full_name", "email",
                     "membership_type", "membership_status")
    search_fields = ("first_name", "last_name", "email")

@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display  = ("member", "book", "borrow_date",
                     "due_date", "status")
    list_filter   = ("status",)


# Register your models here.
