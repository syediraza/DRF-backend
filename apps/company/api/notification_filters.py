import django_filters
from django.db.models import Q
from django.utils import timezone

from apps.company.models import CompanyNotification


class NotificationFilterSet(django_filters.FilterSet):
    section = django_filters.NumberFilter(field_name="Section__id")
    recurrence = django_filters.CharFilter(field_name="Recurrence", lookup_expr="exact")
    state = django_filters.CharFilter(field_name="state", lookup_expr="exact")

    active = django_filters.BooleanFilter(method="filter_active")

    def filter_active(self, queryset, name, value):
        now = timezone.now()
        if value:
            return queryset.filter(
                Q(ScheduledPublish__lte=now) | Q(ScheduledPublish__isnull=True),
                Q(ExpireAt__gte=now) | Q(ExpireAt__isnull=True),
            )
        return queryset.filter(
            Q(ScheduledPublish__gt=now) | Q(ExpireAt__lt=now)
        )

    class Meta:
        model = CompanyNotification
        fields = ["Section", "Recurrence", "state", "active"]
