import django_filters
from django.db.models import Exists, OuterRef, Q

from apps.api_core.filter_helpers import filter_datetime
from apps.activity.models import Activity, CloseDetailValue, PolicyActivity, StatusOption
from apps.broker.models import Broker


class ActivityFilterSet(django_filters.FilterSet):
    activity_code = django_filters.CharFilter(field_name="ActivityCode", lookup_expr="iexact")
    account_type_code = django_filters.CharFilter(field_name="AccountTypeCode", lookup_expr="iexact")
    account_id = django_filters.NumberFilter(field_name="AccountID")
    associated_to_type = django_filters.CharFilter(field_name="AssociatedToType", lookup_expr="icontains")
    associated_to_id = django_filters.NumberFilter(field_name="AssociatedToID")
    activity_id = django_filters.NumberFilter(field_name="ActivityID")
    sync_status = django_filters.BooleanFilter(method="filter_sync_status")
    entered_date_from = django_filters.CharFilter(method="filter_entered_date")
    entered_date_to = django_filters.CharFilter(method="filter_entered_date")
    status = django_filters.CharFilter(method="filter_status")
    broker_id = django_filters.NumberFilter(method="filter_broker_id")

    def filter_broker_id(self, queryset, name, value):
        try:
            broker = Broker.objects.get(id=value)
        except Broker.DoesNotExist:
            return queryset.none()
        return queryset.filter(AccountID=broker.BrokerID, AccountTypeCode__iexact="BROK")

    def filter_sync_status(self, queryset, name, value):
        if value:
            return queryset.filter(SyncStatus=True)
        return queryset.filter(Q(SyncStatus=False) | Q(SyncStatus__isnull=True))

    def filter_entered_date(self, queryset, name, value):
        lookup = "gte" if name == "entered_date_from" else "lte"
        return filter_datetime(queryset, value, "EnteredDate", lookup)

    def filter_status(self, queryset, name, value):
        # An activity is "closed" if it has a StatusOption named closed/complete OR a CloseDetailValue
        # with a non-null ClosedStatus; "open" is the negation. Expressed as EXISTS subqueries rather
        # than join + exclude()/filter() + .distinct(). This keeps the queryset DISTINCT-free, which
        # is critical: the list queryset carries correlated-subquery annotations (broker_name,
        # client_affiliate_name, ...), and DISTINCT forces Postgres to evaluate every annotation for
        # every matched row before de-duplicating — O(all rows) — whereas without DISTINCT, LIMIT/
        # pagination applies first so the annotations are computed for only the returned page.
        # Semantics (and counts) are identical to the previous join+distinct implementation.
        closed_status = StatusOption.objects.filter(
            Activity_id=OuterRef("pk"), OptionName__iregex=r"closed|complete"
        )
        closed_detail = CloseDetailValue.objects.filter(
            Activity_id=OuterRef("pk"), ClosedStatus__isnull=False
        )
        if value == "open":
            return queryset.filter(~Exists(closed_status) & ~Exists(closed_detail))
        elif value == "closed":
            return queryset.filter(Exists(closed_status) | Exists(closed_detail))
        return queryset

    class Meta:
        model = Activity
        fields = [
            "Priority",
            "WhoOwnerCode",
        ]


class PolicyActivityFilterSet(django_filters.FilterSet):
    policy_number = django_filters.CharFilter(field_name="PolicyNumber", lookup_expr="icontains")
    client_id = django_filters.NumberFilter(field_name="client_id")
    policy_id = django_filters.NumberFilter(field_name="policy_id")
    epic_policy_id = django_filters.NumberFilter(field_name="PolicyID")
    epic_client_id = django_filters.NumberFilter(field_name="ClientID")
    status = django_filters.CharFilter(field_name="Status", lookup_expr="iexact")
    transaction_type = django_filters.CharFilter(field_name="TransactionType", lookup_expr="iexact")
    activity_code = django_filters.CharFilter(field_name="ActivityCode", lookup_expr="iexact")
    transaction_date_from = django_filters.DateFilter(field_name="TransactionDate", lookup_expr="gte")
    transaction_date_to = django_filters.DateFilter(field_name="TransactionDate", lookup_expr="lte")

    class Meta:
        model = PolicyActivity
        fields = [
            "ActionType",
            "LineType",
            "PolicyType",
        ]
