from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone

from .models import Book, Member, BorrowRecord
from .serializers import (
    BookSerializer,
    MemberSerializer,
    BorrowRecordSerializer,
    ReturnBookSerializer,
)


# =========================
# BOOK API
# =========================
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "author", "isbn", "category"]

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category__iexact=category)
        return qs

    @action(detail=False, methods=["get"], url_path="available")
    def available(self, request):
        books = self.get_queryset().filter(available_copies__gt=0)
        return Response(self.get_serializer(books, many=True).data)


# =========================
# MEMBER API
# =========================
class MemberViewSet(viewsets.ModelViewSet):
    queryset = Member.objects.all()
    serializer_class = MemberSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ["first_name", "last_name", "email"]

    @action(detail=True, methods=["get"], url_path="history")
    def history(self, request, pk=None):
        records = BorrowRecord.objects.filter(member=self.get_object())
        return Response(BorrowRecordSerializer(records, many=True).data)


# =========================
# BORROW API
# =========================
class BorrowRecordViewSet(viewsets.ModelViewSet):
    queryset = BorrowRecord.objects.select_related("member", "book").all()
    serializer_class = BorrowRecordSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        borrow_status = self.request.query_params.get("status")
        if borrow_status:
            qs = qs.filter(status__iexact=borrow_status)
        return qs

    @action(detail=False, methods=["get"], url_path="overdue")
    def overdue(self, request):
        BorrowRecord.objects.filter(
            status="BORROWED",
            due_date__lt=timezone.now()
        ).update(status="OVERDUE")

        records = self.get_queryset().filter(status="OVERDUE")
        return Response(self.get_serializer(records, many=True).data)

    @action(detail=True, methods=["post"], url_path="return")
    def return_book(self, request, pk=None):
        record = self.get_object()

        if record.status == "RETURNED":
            return Response(
                {"detail": "Already returned."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ReturnBookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        record.return_date = timezone.now()
        record.status = "RETURNED"

        if serializer.validated_data.get("notes"):
            record.notes = serializer.validated_data["notes"]

        record.save()

        # return book copy
        book = record.book
        book.available_copies = min(
            book.available_copies + 1,
            book.total_copies
        )
        book.save()

        return Response(BorrowRecordSerializer(record).data)


# =========================
# DASHBOARD STATS
# =========================
class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        BorrowRecord.objects.filter(
            status="BORROWED",
            due_date__lt=timezone.now()
        ).update(status="OVERDUE")

        return Response({
            "total_books": Book.objects.count(),
            "available_books": Book.objects.filter(
                available_copies__gt=0
            ).count(),
            "total_members": Member.objects.count(),
            "active_borrows": BorrowRecord.objects.filter(
                status="BORROWED"
            ).count(),
            "overdue_borrows": BorrowRecord.objects.filter(
                status="OVERDUE"
            ).count(),
            "returned_today": BorrowRecord.objects.filter(
                status="RETURNED",
                return_date__date=timezone.now().date()
            ).count(),
        })
# Create your views here.
