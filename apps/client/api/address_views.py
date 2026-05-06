from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.client.models import Address

from .address_filters import AddressFilterSet
from .address_serializers import AddressWriteSerializer
from .pagination import ClientPagination
from apps.access_control.rest_permissions import HasFeaturePermission


class AddressListSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="AccountValue.Client.AccountName", read_only=True, default=None)
    client_lookup_code = serializers.CharField(source="AccountValue.Client.ClientLookupCode", read_only=True, default=None)
    client_id = serializers.IntegerField(source="AccountValue.Client.ClientID", read_only=True, default=None)
    account_value_id = serializers.IntegerField(source="AccountValue_id", read_only=True)

    class Meta:
        model = Address
        fields = [
            "id",
            "account_value_id",
            "Street1",
            "Street2",
            "Street3",
            "City",
            "County",
            "StateOrProvinceCode",
            "CountryCode",
            "ZipOrPostalCode",
            "client_name",
            "client_lookup_code",
            "client_id",
        ]


class AddressViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = ClientPagination
    filterset_class = AddressFilterSet
    search_fields = [
        "Street1",
        "City",
        "StateOrProvinceCode",
        "ZipOrPostalCode",
        "CountryCode",
        "AccountValue__Client__AccountName",
        "AccountValue__Client__ClientLookupCode",
    ]
    ordering_fields = [
        "id",
        "City",
        "StateOrProvinceCode",
        "CountryCode",
        "ZipOrPostalCode",
        "Street1",
        "AccountValue__Client__AccountName",
        "AccountValue__Client__ClientLookupCode",
    ]
    ordering = ["-id"]

    def get_queryset(self):
        return Address.objects.select_related(
            "AccountValue__Client"
        ).all().distinct()

    @action(detail=False, methods=["get"], url_path="filter-options")
    def filter_options(self, request):
        cities = (
            Address.objects.exclude(City__isnull=True)
            .exclude(City__exact="")
            .values_list("City", flat=True)
            .distinct()
            .order_by("City")
        )
        states = (
            Address.objects.exclude(StateOrProvinceCode__isnull=True)
            .exclude(StateOrProvinceCode__exact="")
            .values_list("StateOrProvinceCode", flat=True)
            .distinct()
            .order_by("StateOrProvinceCode")
        )
        return Response({"cities": list(cities), "states": list(states)})

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return AddressWriteSerializer
        return AddressListSerializer
