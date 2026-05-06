from rest_framework import viewsets

from apps.core.models import NeedCarrier

from .need_carrier_filters import NeedCarrierFilterSet
from .need_carrier_serializers import (
    NeedCarrierDetailSerializer,
    NeedCarrierListSerializer,
    NeedCarrierWriteSerializer,
)
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class NeedCarrierViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'needcarrier')
    pagination_class = CorePagination
    filterset_class = NeedCarrierFilterSet
    search_fields = [
        "CarrierName",
        "NAICCode",
        "Affiliate__AccountName",
        "User__username",
    ]
    ordering_fields = [
        "id",
        "CarrierName",
        "NAICCode",
        "Affiliate__AccountName",
        "User__username",
        "Timestamp",
    ]
    ordering = ["-Timestamp"]

    def get_queryset(self):
        return (
            NeedCarrier.objects
            .select_related("Affiliate", "User")
            .distinct()
        )

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return NeedCarrierWriteSerializer
        if self.action == "list":
            return NeedCarrierListSerializer
        return NeedCarrierDetailSerializer
