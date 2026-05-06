import django_filters

from apps.core.models import AffiliateUser


class AffiliateUserFilterSet(django_filters.FilterSet):
    username = django_filters.CharFilter(field_name="User__username", lookup_expr="icontains")
    email = django_filters.CharFilter(field_name="User__email", lookup_expr="icontains")
    first_name = django_filters.CharFilter(field_name="User__first_name", lookup_expr="icontains")
    last_name = django_filters.CharFilter(field_name="User__last_name", lookup_expr="icontains")
    affiliate = django_filters.NumberFilter(field_name="Affiliate_id")
    affiliate_name = django_filters.CharFilter(field_name="Affiliate__AccountName", lookup_expr="icontains")
    role = django_filters.NumberFilter(field_name="Role_id")
    role_name = django_filters.CharFilter(field_name="Role__Name", lookup_expr="icontains")
    is_active = django_filters.BooleanFilter(field_name="User__is_active")

    class Meta:
        model = AffiliateUser
        fields = []
