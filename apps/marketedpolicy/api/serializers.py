from rest_framework import serializers

from apps.client.api.serializers import ClientSlimSerializer
from apps.marketedpolicy.models import (
    CarrierResponse,
    CarrierSubmission,
    LineItem,
    MarketedPolicy,
)
from apps.marketedpolicy.utils.status_calculator import calculate_policy_status


class LineItemSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineItem
        fields = [
            "id",
            "LineType",
            "LineTypeCode",
            "LineStatusCode",
            "IssuingLocationCode",
            "Premium",
            "Commission",
            "RequestedPremium",
            "RequestedCommission",
            "ResponsePremium",
            "ResponseCommission",
            "Amount",
            "ResponseAmount",
            "SubmissionStatus",
            "CarrierResponse",
        ]


class CarrierResponseSerializer(serializers.ModelSerializer):
    line_items = serializers.SerializerMethodField()

    class Meta:
        model = CarrierResponse
        fields = [
            "id",
            "CarrierSubmissionID",
            "IssuingCompany",
            "PPEType",
            "PremiumPayable",
            "RequestedTotalCommission",
            "RequestedTotalPremium",
            "ResponseTotalCommission",
            "ResponseTotalPremium",
            "IsReadOnly",
            "Timestamp",
            "SyncStatus",
            "SyncTimestamp",
            "line_items",
        ]

    def get_line_items(self, obj):
        items = []
        for line_items_group in obj.lineitems_set.all():
            items.extend(line_items_group.lineitem_set.all())
        return LineItemSlimSerializer(items, many=True).data


class CarrierSubmissionSerializer(serializers.ModelSerializer):
    carrier_responses = CarrierResponseSerializer(source="carrierresponse_set", many=True, read_only=True)
    response_count = serializers.SerializerMethodField()

    class Meta:
        model = CarrierSubmission
        fields = [
            "id",
            "CarrierSubmissionID",
            "MarketedPolicyID",
            "CarrierSubmissionDescription",
            "SubmissionStatus",
            "RequestedTotalCommission",
            "RequestedTotalPremium",
            "IsReadOnly",
            "Timestamp",
            "SyncStatus",
            "SyncTimestamp",
            "response_count",
            "carrier_responses",
        ]

    def get_response_count(self, obj):
        return obj.carrierresponse_set.count()


class MarketedPolicyListSerializer(serializers.ModelSerializer):
    client = ClientSlimSerializer(read_only=True)
    submission_count = serializers.IntegerField(read_only=True)
    response_count = serializers.IntegerField(read_only=True)
    marketing_status = serializers.SerializerMethodField()
    carrier_submissions = CarrierSubmissionSerializer(source="carriersubmission_set", many=True, read_only=True)

    class Meta:
        model = MarketedPolicy
        fields = [
            "id",
            "MarketedPolicyID",
            "Name",
            "ClientID",
            "AgencyCode",
            "BranchCode",
            "DepartmentCode",
            "EffectiveDate",
            "ExpirationDate",
            "Source",
            "TypeOfBusiness",
            "Timestamp",
            "SyncStatus",
            "SyncTimestamp",
            "client",
            "submission_count",
            "response_count",
            "marketing_status",
            "carrier_submissions",
        ]

    def get_marketing_status(self, obj):
        result = calculate_policy_status(obj)
        variant_map = {
            "bg-success": "success",
            "bg-purple": "secondary",
            "bg-danger": "destructive",
            "bg-orange": "warning",
            "bg-yellow": "warning",
            "bg-primary": "info",
            "bg-grey": "neutral",
        }
        return {
            "status": result["status"],
            "code": result["code"],
            "variant": variant_map.get(result["class"], "neutral"),
        }


class MarketedPolicyDetailSerializer(MarketedPolicyListSerializer):
    class Meta(MarketedPolicyListSerializer.Meta):
        fields = MarketedPolicyListSerializer.Meta.fields
