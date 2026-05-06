import django_filters

from apps.core.models import NeedCarrier


class NeedCarrierFilterSet(django_filters.FilterSet):
    carrier_name = django_filters.CharFilter(field_name="CarrierName", lookup_expr="icontains")

    class Meta:
        model = NeedCarrier
        fields = []
