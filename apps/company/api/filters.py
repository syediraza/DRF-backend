import django_filters
from django.db.models import Q

from apps.api_core.filter_helpers import filter_datetime
from apps.company.models import Company


def _company_inactive_q():
    return Q(ActivationStatus__iexact="Inactive") | Q(ActivationStatus__iexact="INACTIVE")

def _param_is_checked(params, key):
    if key not in params:
        return False
    return str(params.get(key)).lower() in ("true", "1", "yes")


class CompanyFilterSet(django_filters.FilterSet):
    updated_after = django_filters.CharFilter(method="filter_updated")
    updated_before = django_filters.CharFilter(method="filter_updated")
    account_name = django_filters.CharFilter(method="filter_multi_column_search")
    business_name = django_filters.CharFilter(method="filter_multi_column_search")
    lookup_code = django_filters.CharFilter(method="filter_multi_column_search")
    company_id = django_filters.NumberFilter(field_name="CompanyID")
    subcode_code = django_filters.CharFilter(field_name="subcode__Code", lookup_expr="icontains")
    active = django_filters.BooleanFilter(method="filter_active")
    inactive = django_filters.BooleanFilter(method="filter_inactive")
    SEARCH_COLUMN_LOOKUPS = {
        "account_name": ("AccountName", "icontains"),
        "business_name": ("BusinessName", "icontains"),
        "lookup_code": ("LookupCode", "iexact"),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._multi_column_search_applied = False

    def filter_updated(self, queryset, name, value):
        lookup = "gte" if name == "updated_after" else "lte"
        return filter_datetime(queryset, value, "Timestamp", lookup)

    def filter_multi_column_search(self, queryset, name, value):
        if self._multi_column_search_applied:
            return queryset
        self._multi_column_search_applied = True

        query_parts = []
        for param, (field_name, lookup_expr) in self.SEARCH_COLUMN_LOOKUPS.items():
            param_value = self.data.get(param)
            if param_value:
                query_parts.append(Q(**{f"{field_name}__{lookup_expr}": param_value}))

        if not query_parts:
            return queryset

        combined_query = query_parts[0]
        for query_part in query_parts[1:]:
            combined_query |= query_part
        return queryset.filter(combined_query).distinct()

    def filter_active(self, queryset, name, value):
        if _param_is_checked(self.data, "active") and _param_is_checked(self.data, "inactive"):
            return queryset
        return self._filter_activation_status(queryset, not value)

    def filter_inactive(self, queryset, name, value):
        if _param_is_checked(self.data, "active") and _param_is_checked(self.data, "inactive"):
            return queryset
        return self._filter_activation_status(queryset, value)

    def _filter_activation_status(self, queryset, want_inactive):
        inactive_qs = queryset.filter(_company_inactive_q())
        if want_inactive:
            return inactive_qs
        return queryset.exclude(pk__in=inactive_qs.values("pk"))

    class Meta:
        model = Company
        fields = [
            "IsCommercial",
            "IsPersonal",
            "IsBenefits",
        ]
