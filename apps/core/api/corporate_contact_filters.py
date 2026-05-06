import django_filters

from apps.core.models import CorporateContact


class CorporateContactFilterSet(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="Name", lookup_expr="icontains")
    email = django_filters.CharFilter(field_name="EmailAddress", lookup_expr="icontains")
    title = django_filters.CharFilter(field_name="Title", lookup_expr="icontains")
    category = django_filters.NumberFilter(field_name="Category_id")
    phone = django_filters.CharFilter(field_name="PhoneNumber", lookup_expr="icontains")

    class Meta:
        model = CorporateContact
        fields = [
            "Name",
            "EmailAddress",
            "Title",
            "Description",
        ]
