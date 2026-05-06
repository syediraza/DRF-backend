from rest_framework import serializers

from apps.client.models import Address


class AddressWriteSerializer(serializers.ModelSerializer):
    account_value_id = serializers.IntegerField(required=True, source="AccountValue_id")

    class Meta:
        model = Address
        fields = [
            "account_value_id",
            "Street1",
            "Street2",
            "Street3",
            "City",
            "County",
            "StateOrProvinceCode",
            "CountryCode",
            "ZipOrPostalCode",
        ]
