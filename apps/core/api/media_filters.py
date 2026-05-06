import django_filters

from apps.core.models import Media


class MediaFilterSet(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="Name", lookup_expr="icontains")
    active = django_filters.BooleanFilter(field_name="Active")

    class Meta:
        model = Media
        fields = []
