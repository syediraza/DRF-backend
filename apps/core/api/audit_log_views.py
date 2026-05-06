from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.models import UserActionLog

from .audit_log_serializers import AuditLogDetailSerializer, AuditLogListSerializer
from .filters import AuditLogFilterSet
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    filterset_class = AuditLogFilterSet
    search_fields = ["action", "description", "path", "user__username", "user__email"]
    ordering_fields = ["id", "timestamp", "action", "method", "status_code", "user__username"]
    ordering = ["-timestamp"]

    def get_queryset(self):
        return UserActionLog.objects.select_related("user", "session").all()

    def get_serializer_class(self):
        if self.action == "list":
            return AuditLogListSerializer
        return AuditLogDetailSerializer

    @action(detail=False, methods=["get"], url_path="by-entity")
    def by_entity(self, request):
        entity_type = request.query_params.get("entity_type", "")
        entity_id = request.query_params.get("entity_id", "")
        if not entity_type:
            return Response({"error": "entity_type is required"}, status=400)
        qs = self.get_queryset().filter(entity_type=entity_type)
        if entity_id:
            qs = qs.filter(entity_id=entity_id)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = AuditLogListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = AuditLogListSerializer(qs, many=True)
        return Response(serializer.data)
