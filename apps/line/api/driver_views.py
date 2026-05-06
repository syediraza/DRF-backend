from rest_framework import viewsets

from apps.line.models import Driver

from .driver_filters import DriverFilterSet
from .driver_serializers import DriverListSerializer, DriverWriteSerializer
from apps.core.api.pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class DriverViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = CorePagination
    filterset_class = DriverFilterSet
    search_fields = [
        "Name",
        "DriverID",
        "DriverLicenseNumber",
        "StateLicensed",
        "DriverTypeCode",
    ]
    ordering_fields = [
        "id",
        "Name",
        "DriverID",
        "DriverNumber",
        "DriverTypeCode",
        "GenderCode",
        "StateLicensed",
        "YearsExperience",
        "DateOfBirth",
        "Timestamp",
    ]
    ordering = ["-Timestamp"]

    def get_queryset(self):
        return Driver.objects.all()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return DriverWriteSerializer
        return DriverListSerializer
