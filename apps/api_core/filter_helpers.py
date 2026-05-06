from datetime import timezone as dt_timezone

from django.utils import timezone
from django.utils.dateparse import parse_datetime


def filter_datetime(queryset, value, field_name, lookup):
    if not value:
        return queryset
    dt = parse_datetime(value)
    if dt is not None:
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, dt_timezone.utc)
        return queryset.filter(**{f"{field_name}__{lookup}": dt})
    return queryset
