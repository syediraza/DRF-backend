from rest_framework import viewsets

from apps.core.models import UserSession

from .filters import UserSessionFilterSet
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .user_session_serializers import (
    UserSessionDetailSerializer,
    UserSessionListSerializer,
)


class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    filterset_class = UserSessionFilterSet
    search_fields = ["user__username", "user__email", "device", "browser", "platform", "ip_address"]
    ordering_fields = ["id", "login_time", "last_activity", "logout_time", "user__username"]
    ordering = ["-login_time"]

    def get_queryset(self):
        return UserSession.objects.select_related("user").all()

    def get_serializer_class(self):
        if self.action == "list":
            return UserSessionListSerializer
        return UserSessionDetailSerializer
