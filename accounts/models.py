"""
참조: 개발 기능 명세서 v2.0 3.2절(member), 12.1절(Custom User Model)
"""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models


class MemberRole(models.TextChoices):
    CUSTOMER = "CUSTOMER", "고객"
    STAFF = "STAFF", "직원"
    ADMIN = "ADMIN", "관리자"


class MemberStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "정상"
    SUSPENDED = "SUSPENDED", "정지"
    DORMANT = "DORMANT", "휴면"
    WITHDRAWN = "WITHDRAWN", "탈퇴"


class MemberManager(BaseUserManager):
    def create_user(self, login_id, email, password=None, **extra_fields):
        if not login_id:
            raise ValueError("login_id는 필수입니다.")
        email = self.normalize_email(email)
        member = self.model(login_id=login_id, email=email, **extra_fields)
        member.set_password(password)
        member.save(using=self._db)
        return member

    def create_superuser(self, login_id, email, password=None, **extra_fields):
        extra_fields.setdefault("role", MemberRole.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(login_id, email, password, **extra_fields)


class Member(AbstractBaseUser, PermissionsMixin):
    member_id = models.AutoField(primary_key=True)
    login_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(max_length=100, unique=True)
    role = models.CharField(max_length=20, choices=MemberRole.choices, default=MemberRole.CUSTOMER)
    member_status = models.CharField(max_length=20, choices=MemberStatus.choices, default=MemberStatus.ACTIVE)
    joined_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Django Admin(운영관리자 사이트) 접근 여부. 명세서의 role(CUSTOMER/STAFF/ADMIN)과는 별개 개념이다.
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    objects = MemberManager()

    USERNAME_FIELD = "login_id"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "member"

    def __str__(self):
        return self.login_id
