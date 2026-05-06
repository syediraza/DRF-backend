import django_filters

from apps.client.models import Address


class AddressFilterSet(django_filters.FilterSet):
    city = django_filters.CharFilter(field_name="City", lookup_expr="icontains")
    state = django_filters.CharFilter(field_name="StateOrProvinceCode", lookup_expr="iexact")
    country = django_filters.CharFilter(field_name="CountryCode", lookup_expr="iexact")
    zip_code = django_filters.CharFilter(field_name="ZipOrPostalCode", lookup_expr="iexact")
    street = django_filters.CharFilter(field_name="Street1", lookup_expr="icontains")
    client_name = django_filters.CharFilter(method="filter_client_name")
    client_lookup_code = django_filters.CharFilter(method="filter_client_lookup")

    def filter_client_name(self, queryset, name, value):
        return queryset.filter(
            AccountValue__Client__AccountName__icontains=value
        )

    def filter_client_lookup(self, queryset, name, value):
        return queryset.filter(
            AccountValue__Client__ClientLookupCode__iexact=value
        )

    class Meta:
        model = Address
        fields = [
            "City",
            "StateOrProvinceCode",
            "CountryCode",
            "ZipOrPostalCode",
        ]
