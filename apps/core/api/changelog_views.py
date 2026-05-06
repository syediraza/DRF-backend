from rest_framework import viewsets

from apps.core.models import ChangelogVersion, ChangelogItem

from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .changelog_serializers import (
    ChangelogItemSerializer,
    ChangelogVersionListSerializer,
    ChangelogVersionWriteSerializer,
    ChangelogVersionDetailSerializer,
)


class ChangelogVersionViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'changelogversion')
    pagination_class = CorePagination
    queryset = ChangelogVersion.objects.prefetch_related("items").all()
    search_fields = ["version"]
    ordering_fields = ["id", "version", "release_date", "published", "audience"]
    ordering = ["-release_date", "-id"]
    filterset_fields = ["published", "audience"]

    def get_serializer_class(self):
        if self.action == "list":
            return ChangelogVersionListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return ChangelogVersionWriteSerializer
        return ChangelogVersionDetailSerializer


class ChangelogItemViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'changelogversion')
    serializer_class = ChangelogItemSerializer

    def get_queryset(self):
        return ChangelogItem.objects.filter(version_id=self.kwargs["version_pk"])

    def perform_create(self, serializer):
        serializer.save(version_id=self.kwargs["version_pk"])
