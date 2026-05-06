from datetime import timedelta

import django_filters
from django.db.models import Q
from django.utils import timezone

from apps.api_core.filter_helpers import filter_datetime
from apps.marketedpolicy.models import MarketedPolicy


class MarketedPolicyFilterSet(django_filters.FilterSet):
    client_id = django_filters.NumberFilter(field_name="client_id")
    client_epic_id = django_filters.NumberFilter(field_name="ClientID")
    agency_code = django_filters.CharFilter(field_name="AgencyCode", lookup_expr="iexact")
    branch_code = django_filters.CharFilter(field_name="BranchCode", lookup_expr="iexact")
    source = django_filters.CharFilter(field_name="Source", lookup_expr="icontains")
    type_of_business = django_filters.CharFilter(field_name="TypeOfBusiness", lookup_expr="icontains")
    sync_status = django_filters.BooleanFilter(method="filter_sync_status")
    filter_scope = django_filters.CharFilter(method="filter_active_scope")

    effective_date_from = django_filters.CharFilter(method="filter_effective_date")
    effective_date_to = django_filters.CharFilter(method="filter_effective_date")
    expiration_date_from = django_filters.CharFilter(method="filter_expiration_date")
    expiration_date_to = django_filters.CharFilter(method="filter_expiration_date")

    class Meta:
        model = MarketedPolicy
        fields = []

    def filter_sync_status(self, queryset, name, value):
        if value:
            return queryset.filter(SyncStatus=True)
        return queryset.filter(Q(SyncStatus=False) | Q(SyncStatus__isnull=True))

    def filter_effective_date(self, queryset, name, value):
        lookup = "gte" if name == "effective_date_from" else "lte"
        return filter_datetime(queryset, value, "EffectiveDate", lookup)

    def filter_expiration_date(self, queryset, name, value):
        lookup = "gte" if name == "expiration_date_from" else "lte"
        return filter_datetime(queryset, value, "ExpirationDate", lookup)

    def filter_active_scope(self, queryset, name, value):
        if value != "active":
            return queryset
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        return queryset.filter(
            Q(ExpirationDate__gte=now)
            | Q(ExpirationDate__lt=now, ExpirationDate__gte=thirty_days_ago)
        )
