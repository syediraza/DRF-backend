import django_filters
from django.db.models import Q

from apps.api_core.filter_helpers import filter_datetime
from apps.core.models import Employee, User, UserActionLog, UserSession

def _param_is_checked(params, key):
    if key not in params:
        return False
    return str(params.get(key)).lower() in ("true", "1", "yes")


class UserFilterSet(django_filters.FilterSet):
    updated_after = django_filters.CharFilter(method="filter_updated")
    updated_before = django_filters.CharFilter(method="filter_updated")
    username = django_filters.CharFilter(method="filter_multi_column_search")
    email = django_filters.CharFilter(method="filter_multi_column_search")
    first_name = django_filters.CharFilter(method="filter_multi_column_search")
    last_name = django_filters.CharFilter(method="filter_multi_column_search")
    is_staff = django_filters.BooleanFilter(field_name="is_staff")
    is_active = django_filters.BooleanFilter(method="filter_is_active")
    active = django_filters.BooleanFilter(method="filter_is_active")
    inactive = django_filters.BooleanFilter(method="filter_inactive")
    is_superuser = django_filters.BooleanFilter(field_name="is_superuser")
    date_joined_after = django_filters.CharFilter(method="filter_date_joined")
    date_joined_before = django_filters.CharFilter(method="filter_date_joined")
    broker_id = django_filters.NumberFilter(field_name="affiliateuser__Affiliate_id")
    SEARCH_COLUMN_LOOKUPS = {
        "username": ("username", "icontains"),
        "email": ("email", "icontains"),
        "first_name": ("first_name", "icontains"),
        "last_name": ("last_name", "icontains"),
    }

    class Meta:
        model = User
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._multi_column_search_applied = False

    def filter_updated(self, queryset, name, value):
        lookup = "gte" if name == "updated_after" else "lte"
        return filter_datetime(queryset, value, "last_login", lookup)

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

    def filter_date_joined(self, queryset, name, value):
        lookup = "gte" if name == "date_joined_after" else "lte"
        return filter_datetime(queryset, value, "date_joined", lookup)

    def filter_is_active(self, queryset, name, value):
        if _param_is_checked(self.data, "active") and _param_is_checked(self.data, "inactive"):
            return queryset
        return queryset.filter(is_active=bool(value))

    def filter_inactive(self, queryset, name, value):
        if _param_is_checked(self.data, "active") and _param_is_checked(self.data, "inactive"):
            return queryset
        if value:
            return queryset.filter(is_active=False)
        return queryset


class EmployeeFilterSet(django_filters.FilterSet):
    updated_after = django_filters.CharFilter(method="filter_employee_updated")
    updated_before = django_filters.CharFilter(method="filter_employee_updated")

    def filter_employee_updated(self, queryset, name, value):
        lookup = "gte" if name == "updated_after" else "lte"
        return filter_datetime(queryset, value, "user__last_login", lookup)

    epic_username = django_filters.CharFilter(method="filter_multi_column_search")
    user_id = django_filters.NumberFilter(field_name="user_id")
    username = django_filters.CharFilter(method="filter_multi_column_search")
    email = django_filters.CharFilter(method="filter_multi_column_search")
    first_name = django_filters.CharFilter(method="filter_multi_column_search")
    id = django_filters.NumberFilter(field_name="id")
    SEARCH_COLUMN_LOOKUPS = {
        "epic_username": ("EpicUsername", "icontains"),
        "username": ("user__username", "icontains"),
        "email": ("user__email", "icontains"),
        "first_name": ("user__first_name", "icontains"),
    }

    class Meta:
        model = Employee
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._multi_column_search_applied = False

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


class UserSessionFilterSet(django_filters.FilterSet):
    is_active = django_filters.CharFilter(method="filter_is_active")
    browser = django_filters.CharFilter(lookup_expr="icontains")
    platform = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = UserSession
        fields = ["browser", "platform"]

    def filter_is_active(self, queryset, name, value):
        if value.lower() == "active":
            return queryset.filter(is_active=True)
        if value.lower() == "inactive":
            return queryset.filter(is_active=False)
        return queryset


class AuditLogFilterSet(django_filters.FilterSet):
    timestamp_after = django_filters.CharFilter(method="filter_timestamp")
    timestamp_before = django_filters.CharFilter(method="filter_timestamp")
    action = django_filters.CharFilter(lookup_expr="icontains")
    method = django_filters.CharFilter(lookup_expr="iexact")
    username = django_filters.CharFilter(field_name="user__username", lookup_expr="icontains")
    entity_type = django_filters.CharFilter(lookup_expr="icontains")
    entity_id = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = UserActionLog
        fields = []

    def filter_timestamp(self, queryset, name, value):
        lookup = "gte" if name == "timestamp_after" else "lte"
        return filter_datetime(queryset, value, "timestamp", lookup)
