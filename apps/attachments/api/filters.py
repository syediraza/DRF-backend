from django.db.models import Q

import django_filters

from apps.api_core.filter_helpers import filter_datetime
from apps.attachments.models import Attachment
from apps.broker.models import Broker


class AttachmentFilterSet(django_filters.FilterSet):
    account_id = django_filters.NumberFilter(field_name="AccountID")
    account_type_code = django_filters.CharFilter(field_name="AccountTypeCode", lookup_expr="iexact")
    attachment_id = django_filters.NumberFilter(field_name="AttachmentID")
    folder = django_filters.CharFilter(field_name="Folder", lookup_expr="iexact")
    description = django_filters.CharFilter(field_name="Description", lookup_expr="icontains")
    is_inactive = django_filters.BooleanFilter(field_name="IsInactive")
    sync_status = django_filters.BooleanFilter(method="filter_sync_status")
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

    def filter_attached_date(self, queryset, name, value):
        lookup = "gte" if name == "attached_date_from" else "lte"
        return filter_datetime(queryset, value, "AttachedDate", lookup)

    attached_to_type = django_filters.CharFilter(
        field_name="attachedtos__attachedtoitem__AttachedToType",
        lookup_expr="icontains",
    )
    attached_to_id = django_filters.NumberFilter(
        field_name="attachedtos__attachedtoitem__AttachedToID",
    )
    attached_date_from = django_filters.CharFilter(method="filter_attached_date")
    attached_date_to = django_filters.CharFilter(method="filter_attached_date")
    is_important_policy_document = django_filters.BooleanFilter(field_name="IsImportantPolicyDocument")

    class Meta:
        model = Attachment
        fields = []
