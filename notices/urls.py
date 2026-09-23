from django.urls import path

from . import views

urlpatterns = [
    path("notices/", views.NoticeListView.as_view(), name="notice-list"),
    path("notices/<int:notice_id>/", views.NoticeDetailView.as_view(), name="notice-detail"),
    path("admin/notices/", views.AdminNoticeCreateView.as_view(), name="admin-notice-create"),
]
