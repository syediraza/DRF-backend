import django_filters

from apps.line.models import Driver


class DriverFilterSet(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="Name", lookup_expr="icontains")
    driver_id = django_filters.NumberFilter(field_name="DriverID")
    state = django_filters.CharFilter(field_name="StateLicensed", lookup_expr="iexact")
    license_number = django_filters.CharFilter(field_name="DriverLicenseNumber", lookup_expr="icontains")

    class Meta:
        model = Driver
        fields = ["Name", "DriverID", "StateLicensed", "DriverLicenseNumber"]
