"""
참조: 14.7절(디지털 티켓 QR), 14.8절(STAFF 검표 화면)
"""
from rest_framework import generics
from rest_framework.views import APIView

from common.permissions import IsStaffOrAdmin
from common.response import success_response

from . import services
from .models import Ticket, TicketStatus
from .serializers import TicketSerializer, TicketVerifySerializer


class TicketListView(generics.ListAPIView):
    """GET /api/tickets/ — 14.6절 마이페이지"""

    serializer_class = TicketSerializer

    def get_queryset(self):
        return Ticket.objects.filter(reservation_seat__reservation__member=self.request.user)


class TicketDetailView(generics.RetrieveAPIView):
    """GET /api/tickets/{ticket_code}/ — 14.7절"""

    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    lookup_url_kwarg = "ticket_code"
    lookup_field = "ticket_code"


class TicketVerifyView(APIView):
    """POST /api/tickets/verify/ — 14.8절, STAFF/ADMIN 전용"""

    permission_classes = [IsStaffOrAdmin]

    def post(self, request):
        serializer = TicketVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = services.verify_ticket(serializer.validated_data["qr_token"], request.user)
        return success_response(TicketSerializer(ticket).data)


class AdminTicketBlockView(APIView):
    """PATCH /api/admin/tickets/{id}/block/ — 10.5절/11.1절. 실제 권한은 ADMIN 전용이어야
    한다(18장: STAFF 권한 범위 확정 필요). 확정 전까지 IsStaffOrAdmin으로 둔다."""

    permission_classes = [IsStaffOrAdmin]

    def patch(self, request, ticket_id):
        ticket = Ticket.objects.get(pk=ticket_id)
        ticket.ticket_status = TicketStatus.BLOCKED
        ticket.save(update_fields=["ticket_status", "updated_at"])
        return success_response(TicketSerializer(ticket).data)
