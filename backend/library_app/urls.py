from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BookViewSet, MemberViewSet,
    BorrowRecordViewSet, DashboardStatsView
)

# The router auto-creates all CRUD URLs for each ViewSet
router = DefaultRouter()
router.register(r"books",   BookViewSet,         basename="book")
router.register(r"members", MemberViewSet,       basename="member")
router.register(r"borrows", BorrowRecordViewSet, basename="borrow")

urlpatterns = [
    path("", include(router.urls)),
    path("stats/", DashboardStatsView.as_view(), name="stats"),
]
