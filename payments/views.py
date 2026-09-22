"""
참조: 14.4절(결제 화면)
"""
from rest_framework.views import APIView

from common.response import success_response
from coupons.models import Coupon
from reservations.models import Reservation

from . import services
from .models import Payment
from .serializers import PaymentCreateSerializer, PaymentDetailSerializer


class PaymentCreateView(APIView):
    """POST /api/payments/ — 14.4절 '결제하기' 버튼.
    TODO(18장/15.2절): request.user와 reservation.member 소유권 검증(common.permissions.IsOwner) 추가."""

    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        reservation = Reservation.objects.get(pk=data["reservation_id"])
        coupon = Coupon.objects.get(pk=data["coupon_id"]) if data.get("coupon_id") else None

        payment = services.confirm_payment(reservation, data["payment_method"], coupon)
        return success_response(PaymentDetailSerializer(payment).data, status=201)


class PaymentRefundView(APIView):
    """POST /api/payments/{id}/refund/ — 8장"""

    def post(self, request, payment_id):
        payment = Payment.objects.get(pk=payment_id)
        services.refund_payment(payment)
        return success_response(PaymentDetailSerializer(payment).data)
