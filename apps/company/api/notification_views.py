from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from apps.company.models import CompanyNotification, NotificationCategory, NotificationSection, NotificationTag, UserNotificationHistory

from .notification_filters import NotificationFilterSet
from .notification_serializers import (
    NotificationCategorySerializer,
    NotificationDetailSerializer,
    NotificationListSerializer,
    NotificationSectionSerializer,
    NotificationTagSerializer,
    NotificationWriteSerializer,
)
from .pagination import CompanyPagination
from apps.access_control.rest_permissions import HasFeaturePermission


class NotificationCategoryViewSet(viewsets.ModelViewSet):
    queryset = NotificationCategory.objects.all()
    serializer_class = NotificationCategorySerializer
    permission_classes = [HasFeaturePermission]
    http_method_names = ["get", "post", "patch", "delete"]


class NotificationTagViewSet(viewsets.ModelViewSet):
    queryset = NotificationTag.objects.all()
    serializer_class = NotificationTagSerializer
    permission_classes = [HasFeaturePermission]
    http_method_names = ["get", "post", "patch", "delete"]


class NotificationSectionListView(viewsets.GenericViewSet):
    queryset = NotificationSection.objects.all()
    serializer_class = NotificationSectionSerializer
    permission_classes = [HasFeaturePermission]

    def list(self, request):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = CompanyPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = NotificationFilterSet
    search_fields = ["Title", "Body"]
    ordering_fields = [
        "id", "Title", "Section", "state", "EventStartDateTime", "EventEndDateTime",
        "ScheduledPublish", "ExpireAt", "Recurrence", "Created", "LastUpdated",
        "Company__AccountName", "Broker__AccountName",
    ]
    ordering = ["-Created"]

    def get_queryset(self):
        qs = CompanyNotification.objects.select_related("Company", "Broker", "Section")
        if self.action == "list":
            return qs
        return qs.prefetch_related("Categories", "Tags")

    def get_serializer_class(self):
        if self.action == "list":
            return NotificationListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return NotificationWriteSerializer
        return NotificationDetailSerializer

    @action(detail=True, methods=["patch"], url_path="mark-read")
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()
        history, _ = UserNotificationHistory.objects.get_or_create(
            User=request.user,
            Notification=notification,
        )
        history.IsRead = True
        from django.utils import timezone
        history.ReadAt = timezone.now()
        history.save(update_fields=["IsRead", "ReadAt"])
        serializer = NotificationDetailSerializer(notification, context={"request": request})
        return Response(serializer.data)
