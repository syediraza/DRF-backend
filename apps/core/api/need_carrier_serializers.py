from rest_framework import serializers

from apps.core.models import NeedCarrier


class NeedCarrierListSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True, allow_null=True)
    username = serializers.CharField(source="User.username", read_only=True, allow_null=True)
    Timestamp = serializers.DateTimeField(format="%m/%d/%Y %I:%M %p", allow_null=True)

    class Meta:
        model = NeedCarrier
        fields = [
            "id",
            "CarrierName",
            "NAICCode",
            "Affiliate",
            "User",
            "affiliate_name",
            "username",
            "Timestamp",
            "UploadedDocument",
        ]


class NeedCarrierDetailSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True, allow_null=True)
    username = serializers.CharField(source="User.username", read_only=True, allow_null=True)
    Timestamp = serializers.DateTimeField(format="%m/%d/%Y %I:%M %p", allow_null=True)

    class Meta:
        model = NeedCarrier
        fields = [
            "id",
            "CarrierName",
            "NAICCode",
            "Affiliate",
            "User",
            "affiliate_name",
            "username",
            "Timestamp",
            "UploadedDocument",
        ]


class NeedCarrierWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = NeedCarrier
        fields = [
            "CarrierName",
            "NAICCode",
            "UploadedDocument",
            "Affiliate",
            "User",
        ]
