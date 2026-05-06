from rest_framework import viewsets

from apps.core.models import Webinar

from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .webinar_filters import WebinarFilterSet
from .webinar_serializers import WebinarDetailSerializer, WebinarListSerializer, WebinarWriteSerializer


class WebinarViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'webinar')
    pagination_class = CorePagination
    filterset_class = WebinarFilterSet
    search_fields = [
        "Name",
        "Description",
    ]
    ordering_fields = [
        "id",
        "Name",
        "Description",
        "Active",
        "Order",
    ]
    ordering = ["Order"]

    def get_queryset(self):
        return Webinar.objects.all().distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return WebinarListSerializer
        if self.action in ("create", "update", "partial_update"):
            return WebinarWriteSerializer
        return WebinarDetailSerializer
