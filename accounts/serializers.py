"""
참조: 개발 기능 명세서 v2.0 14.6절(마이페이지), 11.1절(회원 관리), 14.9절(관리자 화면)
"""
from rest_framework import serializers

from .models import Member, MemberRole, MemberStatus


class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Member
        fields = ["member_id", "login_id", "name", "phone", "email", "role", "member_status", "joined_at"]
        read_only_fields = fields


class MemberRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Member
        fields = ["login_id", "name", "phone", "email", "password"]

    def create(self, validated_data):
        return Member.objects.create_user(**validated_data)


class MemberStatusUpdateSerializer(serializers.Serializer):
    """11.1절: ACTIVE <-> SUSPENDED 상태 변경, STAFF/CUSTOMER 권한 변경."""

    member_status = serializers.ChoiceField(choices=MemberStatus.choices, required=False)
    role = serializers.ChoiceField(choices=MemberRole.choices, required=False)


class StaffAccountCreateSerializer(serializers.ModelSerializer):
    """14.9절: 관리자 페이지 '직원 아이디 부여'. role은 항상 STAFF로 고정된다."""

    password = serializers.CharField(write_only=True)

    class Meta:
        model = Member
        fields = ["member_id", "login_id", "name", "phone", "email", "password"]
        read_only_fields = ["member_id"]

    def create(self, validated_data):
        validated_data["role"] = MemberRole.STAFF
        return Member.objects.create_user(**validated_data)
