from django.db.models import OuterRef, Subquery

from rest_framework import viewsets

from apps.contact.models import BusinessIndividualOption, Contact

from .filters import ContactFilterSet
from .pagination import ContactPagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .serializers import ContactDetailSerializer, ContactListSerializer


class ContactViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = ContactPagination
    filterset_class = ContactFilterSet
    search_fields = [
        "BusinessName",
        "FirstName",
        "LastName",
        "ContactID",
        "Description",
    ]
    ordering_fields = [
        "id",
        "ContactID",
        "AccountType",
        "BusinessName",
        "FirstName",
        "LastName",
        "contact_type",
        "Timestamp",
        "SyncStatus",
    ]
    ordering = ["-id"]

    def get_queryset(self):
        qs = Contact.objects.all().distinct()
        if self.action == "list":
            bio_qs = BusinessIndividualOption.objects.filter(Contact=OuterRef("pk"))
            qs = qs.annotate(
                contact_type=Subquery(bio_qs.values("OptionName")[:1]),
                _bio_value=Subquery(bio_qs.values("Value")[:1]),
            )
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return ContactListSerializer
        return ContactDetailSerializer

    def perform_create(self, serializer):
        serializer.save()
