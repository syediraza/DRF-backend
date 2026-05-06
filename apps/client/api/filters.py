import django_filters
from django.db.models import Q

from apps.api_core.filter_helpers import filter_datetime
from apps.broker.models import Broker
from apps.client.models import Client


class ClientFilterSet(django_filters.FilterSet):
    created_on_from = django_filters.DateFilter(field_name="CreatedOn", lookup_expr="gte")
    created_on_to = django_filters.DateFilter(field_name="CreatedOn", lookup_expr="lte")
    updated_after = django_filters.CharFilter(method="filter_updated")
    updated_before = django_filters.CharFilter(method="filter_updated")
    is_prospect = django_filters.BooleanFilter(method="filter_type")
    active = django_filters.BooleanFilter(method="filter_status")
    inactive = django_filters.BooleanFilter(method="filter_status")
    broker_id = django_filters.NumberFilter(method="filter_broker_id")
    insured = django_filters.BooleanFilter(method="filter_type")
    account_name = django_filters.CharFilter(method="filter_multi_column_search")
    client_lookup_code = django_filters.CharFilter(method="filter_multi_column_search")
    policy_number = django_filters.CharFilter(method="filter_multi_column_search")
    broker_account_name = django_filters.CharFilter(method="filter_broker_account_name")

    SEARCH_COLUMN_LOOKUPS = {
        "account_name": ("AccountName", "icontains"),
        "client_lookup_code": ("ClientLookupCode", "iexact"),
        "policy_number": ("policy__PolicyNumber", "icontains"),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._multi_column_search_applied = False

    def filter_updated(self, queryset, name, value):
        lookup = "gte" if name == "updated_after" else "lte"
        return filter_datetime(queryset, value, "Timestamp", lookup)

    def filter_type(self, queryset, name, value):
        if not value:
            return queryset
        is_prospect_val = self.form.cleaned_data.get("is_prospect")
        insured_val = self.form.cleaned_data.get("insured")
        if is_prospect_val and insured_val:
            return queryset
        if name == "is_prospect":
            return queryset.filter(IsProspectFlag=True)
        return queryset.filter(Q(IsProspectFlag=False) | Q(IsProspectFlag__isnull=True))

    def filter_status(self, queryset, name, value):
        if not value:
            return queryset
        active_val = self.form.cleaned_data.get("active")
        inactive_val = self.form.cleaned_data.get("inactive")
        if active_val and inactive_val:
            return queryset
        inactive_qs = queryset.exclude(InActivateReason__isnull=True).exclude(InActivateReason="")
        if name == "inactive":
            return queryset.filter(pk__in=inactive_qs.values("pk"))
        return queryset.exclude(pk__in=inactive_qs.values("pk"))

    def filter_broker_id(self, queryset, name, value):
        try:
            broker = Broker.objects.get(id=value)
        except Broker.DoesNotExist:
            return queryset.none()
        return queryset.filter(
            Q(broker_id=value) |
            Q(epic_broker_id=broker.BrokerID) |
            Q(categorieshistoryvalue__relationships__relationshipitem__RelatedAccountLookupCode=broker.LookupCode)
        )

    def filter_broker_account_name(self, queryset, name, value):
        if self._multi_column_search_applied:
            return queryset
        self._multi_column_search_applied = True

        query_parts = []
        for param, (field_name, lookup_expr) in self.SEARCH_COLUMN_LOOKUPS.items():
            param_value = self.data.get(param)
            if param_value:
                query_parts.append(Q(**{f"{field_name}__{lookup_expr}": param_value}))

        broker_query = self.data.get("broker_account_name")
        if broker_query:
            matching_lookup_codes = Broker.objects.filter(
                AccountName__icontains=broker_query
            ).values_list("LookupCode", flat=True)
            query_parts.append(
                Q(broker__AccountName__icontains=broker_query) |
                Q(
                    categorieshistoryvalue__relationships__relationshipitem__RelatedAccountType="BROK",
                    categorieshistoryvalue__relationships__relationshipitem__RelatedAccountLookupCode__in=matching_lookup_codes,
                )
            )

        if not query_parts:
            return queryset

        combined_query = query_parts[0]
        for query_part in query_parts[1:]:
            combined_query |= query_part

        return queryset.filter(combined_query).distinct()

    def filter_multi_column_search(self, queryset, name, value):
        if self._multi_column_search_applied:
            return queryset
        return self.filter_broker_account_name(queryset, "broker_account_name", self.data.get("broker_account_name"))

    class Meta:
        model = Client
        fields = [
            "SyncStatus",
            "IsCommercial",
            "IsPersonal",
            "IsBenefits",
            "IsProspectFlag",
            "broker",
        ]
