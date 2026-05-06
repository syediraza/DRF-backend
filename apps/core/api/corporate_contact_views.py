from rest_framework import viewsets

from apps.core.models import CorporateContact

from .corporate_contact_filters import CorporateContactFilterSet
from .corporate_contact_serializers import (
    CorporateContactDetailSerializer,
    CorporateContactListSerializer,
    CorporateContactWriteSerializer,
)
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class CorporateContactViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'corporatecontact')
    pagination_class = CorePagination
    filterset_class = CorporateContactFilterSet
    search_fields = [
        "Name",
        "EmailAddress",
        "Title",
        "PhoneNumber",
        "Description",
    ]
    ordering_fields = [
        "id",
        "Name",
        "EmailAddress",
        "Title",
        "PhoneNumber",
        "Description",
        "Category__Category",
    ]
    ordering = ["-id"]

    def get_queryset(self):
        return CorporateContact.objects.prefetch_related("Types").select_related("Category").distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return CorporateContactListSerializer
        if self.action in ("create", "update", "partial_update"):
            return CorporateContactWriteSerializer
        return CorporateContactDetailSerializer
