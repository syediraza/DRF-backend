from rest_framework import serializers

from apps.client.models import AccountValue


class AccountValueSlimSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="Client.AccountName", read_only=True)
    client_lookup_code = serializers.CharField(source="Client.ClientLookupCode", read_only=True)

    class Meta:
        model = AccountValue
        fields = [
            "id",
            "client_name",
            "client_lookup_code",
        ]
