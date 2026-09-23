"""
참조: 개발 기능 명세서 v2.0 13.3절(API 목록), 14.9절(관리자 화면), 11.1절
"""
from django.contrib.auth import authenticate, login, logout
from rest_framework import generics, permissions
from rest_framework.views import APIView

from common.exceptions import PermissionDeniedError
from common.mixins import EnvelopeMixin
from common.permissions import IsAdmin
from common.response import success_response

from .models import Member, MemberRole
from .serializers import (
    MemberRegisterSerializer,
    MemberSerializer,
    MemberStatusUpdateSerializer,
    StaffAccountCreateSerializer,
)


class LoginView(APIView):
    """POST /api/auth/login/"""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        login_id = request.data.get("login_id")
        password = request.data.get("password")
        member = authenticate(request, login_id=login_id, password=password)
        if member is None:
            raise PermissionDeniedError("아이디 또는 비밀번호가 올바르지 않습니다.")
        login(request, member)
        return success_response(MemberSerializer(member).data)


class LogoutView(APIView):
    """POST /api/auth/logout/"""

    def post(self, request):
        logout(request)
        return success_response()


class MemberRegisterView(EnvelopeMixin, generics.CreateAPIView):
    """POST /api/auth/register/ — 14장 회원가입 화면"""

    queryset = Member.objects.all()
    serializer_class = MemberRegisterSerializer
    permission_classes = [permissions.AllowAny]


class AdminMemberListView(EnvelopeMixin, generics.ListAPIView):
    """GET /api/admin/members/ — 11.1절 회원 관리 목록"""

    queryset = Member.objects.all().order_by("-joined_at")
    serializer_class = MemberSerializer
    permission_classes = [IsAdmin]


class AdminMemberStatusUpdateView(APIView):
    """PATCH /api/admin/members/{id}/status/ — 11.1절"""

    permission_classes = [IsAdmin]

    def patch(self, request, member_id):
        member = Member.objects.get(pk=member_id)
        serializer = MemberStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        changed_fields = list(serializer.validated_data.keys())
        for field, value in serializer.validated_data.items():
            setattr(member, field, value)
        member.save(update_fields=changed_fields + ["updated_at"])
        return success_response(MemberSerializer(member).data)


class AdminStaffListCreateView(EnvelopeMixin, generics.ListCreateAPIView):
    """GET/POST /api/admin/staff/ — 14.9절 관리자 페이지 '직원 목록 조회' / '직원 아이디 부여'.
    GET은 MemberSerializer로 목록을, POST는 StaffAccountCreateSerializer로 계정 발급을 처리한다
    (하나의 URL에 조회/생성을 함께 두는 유일한 예외 — member_status 등 상세 변경은 여전히
    AdminMemberStatusUpdateView를 통해서만 한다)."""

    queryset = Member.objects.filter(role=MemberRole.STAFF).order_by("-joined_at")
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        return StaffAccountCreateSerializer if self.request.method == "POST" else MemberSerializer
