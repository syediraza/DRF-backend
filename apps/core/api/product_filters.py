import django_filters

from apps.core.models import Product


class ProductFilterSet(django_filters.FilterSet):
    title = django_filters.CharFilter(field_name="title", lookup_expr="icontains")
    is_published = django_filters.BooleanFilter(field_name="is_published")
    category = django_filters.NumberFilter(field_name="categories__id")

    class Meta:
        model = Product
        fields = []
