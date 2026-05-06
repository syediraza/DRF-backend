from django.db.models import Q

import django_filters

from apps.api_core.filter_helpers import filter_datetime
from apps.broker.models import Broker
from apps.policy.models import Policy


class PolicyFilterSet(django_filters.FilterSet):
    updated_after = django_filters.CharFilter(method="filter_updated")
    updated_before = django_filters.CharFilter(method="filter_updated")
    policy_number = django_filters.CharFilter(field_name="PolicyNumber", lookup_expr="icontains")
    client_id = django_filters.NumberFilter(field_name="client_id")
    broker_id = django_filters.NumberFilter(method="filter_broker_id")
    client_lookup_code = django_filters.CharFilter(field_name="client__ClientLookupCode", lookup_expr="iexact")
    account_id = django_filters.NumberFilter(field_name="AccountID")
    policy_id = django_filters.NumberFilter(field_name="PolicyID")
    department_code = django_filters.CharFilter(field_name="DepartmentCode", lookup_expr="iexact")
    status_code = django_filters.CharFilter(field_name="StatusCode", lookup_expr="iexact")
    line_type_code = django_filters.CharFilter(field_name="LineTypeCode", lookup_expr="iexact")
    issuing_company_lookup_code = django_filters.CharFilter(
        field_name="IssuingCompanyLookupCode",
        lookup_expr="iexact",
    )
    effective_date_from = django_filters.DateFilter(field_name="EffectiveDate", lookup_expr="gte")
    effective_date_to = django_filters.DateFilter(field_name="EffectiveDate", lookup_expr="lte")
    expiration_date_from = django_filters.DateFilter(field_name="ExpirationDate", lookup_expr="gte")
    expiration_date_to = django_filters.DateFilter(field_name="ExpirationDate", lookup_expr="lte")
    sync_status = django_filters.BooleanFilter(method="filter_sync_status")

    def filter_updated(self, queryset, name, value):
        lookup = "gte" if name == "updated_after" else "lte"
        return filter_datetime(queryset, value, "Timestamp", lookup)

    def filter_sync_status(self, queryset, name, value):
        if value:
            return queryset.filter(SyncStatus=True)
        return queryset.filter(Q(SyncStatus=False) | Q(SyncStatus__isnull=True))

    def filter_broker_id(self, queryset, name, value):
        try:
            broker = Broker.objects.get(id=value)
        except Broker.DoesNotExist:
            return queryset.none()
        return queryset.filter(
            Q(client__broker_id=value) |
            Q(client__epic_broker_id=broker.BrokerID) |
            Q(client__categorieshistoryvalue__relationships__relationshipitem__RelatedAccountLookupCode=broker.LookupCode)
        )

    class Meta:
        model = Policy
        fields = [
            "DepartmentCode",
            "PolicyTypeCode",
            "StatusCode",
        ]
