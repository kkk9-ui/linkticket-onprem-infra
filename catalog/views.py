"""
참조: 14.1~14.3절(공연 목록/상세/좌석 선택 화면)
"""
from rest_framework import generics, permissions
from rest_framework.views import APIView

from common.permissions import IsAdmin
from common.response import success_response

from . import services
from .models import Performance, PerformanceSchedule, Seat
from .serializers import (
    PerformanceDetailSerializer,
    PerformanceListSerializer,
    PerformanceScheduleSerializer,
    SeatSerializer,
)


class PerformanceListView(generics.ListAPIView):
    """GET /api/performances/ — 14.1절"""

    serializer_class = PerformanceListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Performance.objects.all()
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(performance_status=status_param)
        return qs


class PerformanceDetailView(generics.RetrieveAPIView):
    """GET /api/performances/{id}/ — 14.2절"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    lookup_url_kwarg = "performance_id"
    lookup_field = "performance_id"
    permission_classes = [permissions.AllowAny]


class PerformanceScheduleListView(generics.ListAPIView):
    """GET /api/performances/{id}/schedules/ — 14.2절"""

    serializer_class = PerformanceScheduleSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return PerformanceSchedule.objects.filter(performance_id=self.kwargs["performance_id"])


class ScheduleSeatListView(generics.ListAPIView):
    """GET /api/schedules/{id}/seats/ — 14.3절"""

    serializer_class = SeatSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Seat.objects.filter(schedule_id=self.kwargs["schedule_id"])


class SeatHoldView(APIView):
    """POST/DELETE /api/seats/{id}/hold/ — 14.3절, 5.1절, 6.4절"""

    def post(self, request, seat_id):
        seat = Seat.objects.get(pk=seat_id)
        client_ip = request.META.get("REMOTE_ADDR", "")
        services.hold_seat(request.user.member_id, seat.schedule_id, seat_id, client_ip)
        return success_response({"seat_id": seat_id, "held_for_seconds": 300})

    def delete(self, request, seat_id):
        seat = Seat.objects.get(pk=seat_id)
        services.release_seat_hold(request.user.member_id, seat.schedule_id, seat_id)
        return success_response()


class AdminPerformanceCreateView(generics.CreateAPIView):
    """POST /api/admin/performances/ — 11.1절 공연 관리"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    permission_classes = [IsAdmin]


class AdminPerformanceUpdateView(generics.UpdateAPIView):
    """PATCH /api/admin/performances/{id}/"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    lookup_url_kwarg = "performance_id"
    lookup_field = "performance_id"
    permission_classes = [IsAdmin]
