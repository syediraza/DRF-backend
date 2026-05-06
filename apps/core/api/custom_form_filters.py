import django_filters

from apps.core.models import CustomForm


class CustomFormFilterSet(django_filters.FilterSet):
    type = django_filters.CharFilter(field_name="Type", lookup_expr="iexact")
    sub_category = django_filters.NumberFilter(field_name="FormSubCategories__id")
    has_url = django_filters.BooleanFilter(field_name="URL", lookup_expr="isnull", exclude=True)

    class Meta:
        model = CustomForm
        fields = []
