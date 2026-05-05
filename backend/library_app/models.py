from django.db import models
from django.utils import timezone
from datetime import timedelta


class Book(models.Model):
    CATEGORY_CHOICES = [
        ("FICTION",     "Fiction"),
        ("NON_FICTION", "Non-Fiction"),
        ("SCIENCE",     "Science"),
        ("TECHNOLOGY",  "Technology"),
        ("HISTORY",     "History"),
        ("BIOGRAPHY",   "Biography"),
        ("REFERENCE",   "Reference"),
        ("OTHER",       "Other"),
    ]
    title            = models.CharField(max_length=255)
    author           = models.CharField(max_length=255)
    isbn             = models.CharField(max_length=20, unique=True,
                           blank=True, null=True)
    category         = models.CharField(max_length=20,
                           choices=CATEGORY_CHOICES, default="OTHER")
    description      = models.TextField(blank=True, null=True)
    total_copies     = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    date_added       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} by {self.author}"

    @property
    def is_available(self):
        return self.available_copies > 0


class Member(models.Model):
    MEMBERSHIP_CHOICES = [
        ("STUDENT", "Student"),
        ("FACULTY", "Faculty"),
        ("STAFF",   "Staff"),
        ("GUEST",   "Guest"),
    ]
    STATUS_CHOICES = [
        ("ACTIVE",    "Active"),
        ("INACTIVE",  "Inactive"),
        ("SUSPENDED", "Suspended"),
    ]
    first_name        = models.CharField(max_length=100)
    last_name         = models.CharField(max_length=100)
    email             = models.EmailField(unique=True)
    phone             = models.CharField(max_length=20, blank=True, null=True)
    membership_type   = models.CharField(max_length=10,
                            choices=MEMBERSHIP_CHOICES, default="STUDENT")
    membership_status = models.CharField(max_length=10,
                            choices=STATUS_CHOICES, default="ACTIVE")
    registration_date = models.DateTimeField(auto_now_add=True)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.full_name


def default_due_date():
    """Books are due 14 days after borrowing."""
    return timezone.now() + timedelta(days=14)


class BorrowRecord(models.Model):
    STATUS_CHOICES = [
        ("BORROWED", "Borrowed"),
        ("RETURNED", "Returned"),
        ("OVERDUE",  "Overdue"),
    ]
    # ForeignKey = one member can have many borrow records
    member      = models.ForeignKey(Member, on_delete=models.CASCADE,
                      related_name="borrow_records")
    book        = models.ForeignKey(Book, on_delete=models.CASCADE,
                      related_name="borrow_records")
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date    = models.DateTimeField(default=default_due_date)
    return_date = models.DateTimeField(blank=True, null=True)
    status      = models.CharField(max_length=10,
                      choices=STATUS_CHOICES, default="BORROWED")
    notes       = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-borrow_date"]

    @property
    def is_overdue(self):
        return self.status == "BORROWED" and timezone.now() > self.due_date

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        # Auto-flag overdue
        if self.status == "BORROWED" and timezone.now() > self.due_date:
            self.status = "OVERDUE"
        super().save(*args, **kwargs)
        # When a new borrow is created, decrement available copies
        if is_new:
            self.book.available_copies = max(0,
                self.book.available_copies - 1)
            self.book.save()


# Create your models here.
