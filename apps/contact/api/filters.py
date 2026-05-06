import django_filters

from apps.contact.models import Contact


class ContactFilterSet(django_filters.FilterSet):
    account_type = django_filters.CharFilter(field_name="AccountType", lookup_expr="iexact")
    business_name = django_filters.CharFilter(field_name="BusinessName", lookup_expr="icontains")
    first_name = django_filters.CharFilter(field_name="FirstName", lookup_expr="icontains")
    last_name = django_filters.CharFilter(field_name="LastName", lookup_expr="icontains")
    contact_id = django_filters.NumberFilter(field_name="ContactID")

    class Meta:
        model = Contact
        fields = [
            "AccountType",
            "SyncStatus",
        ]
