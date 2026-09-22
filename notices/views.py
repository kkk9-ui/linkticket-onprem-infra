from rest_framework import generics

from common.permissions import IsAdmin

from .models import Notice
from .serializers import NoticeSerializer


class NoticeListView(generics.ListAPIView):
    """GET /api/notices/ — is_published=True만 노출"""

    serializer_class = NoticeSerializer

    def get_queryset(self):
        return Notice.objects.filter(is_published=True).order_by("-published_at")


class NoticeDetailView(generics.RetrieveAPIView):
    queryset = Notice.objects.filter(is_published=True)
    serializer_class = NoticeSerializer
    lookup_url_kwarg = "notice_id"
    lookup_field = "notice_id"


class AdminNoticeCreateView(generics.CreateAPIView):
    """POST /api/admin/notices/"""

    queryset = Notice.objects.all()
    serializer_class = NoticeSerializer
    permission_classes = [IsAdmin]
