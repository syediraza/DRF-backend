from rest_framework import serializers

from apps.activity.api.serializers import ActivitySlimSerializer, AttachmentSlimSerializer
from apps.activity.models import PolicyActivity
from apps.client.api.serializers import ClientSlimSerializer
from apps.line.models import Line
from apps.policy.models import BillingModeOption, EndorsementRequest, Policy


class BillingModeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillingModeOption
        fields = ["id", "OptionName", "Value"]


class LineSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Line
        fields = [
            "id",
            "LineID",
            "LineTypeCode",
            "LineTypeDescription",
            "StatusCode",
            "EstimatedPremium",
            "IssuingCompanyLookupCode",
        ]


class PolicyActivitySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyActivity
        fields = [
            "id",
            "ActivityCode",
            "PolicyNumber",
            "TransactionType",
            "Status",
            "TransactionDate",
            "ActivityID",
        ]


class EndorsementRequestSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = EndorsementRequest
        fields = [
            "id",
            "TypeOfChange",
            "CoverageType",
            "EndorsementDateRequested",
            "created_at",
        ]


class PolicyListSerializer(serializers.ModelSerializer):
    client = ClientSlimSerializer(read_only=True)
    client_name = serializers.CharField(read_only=True)
    broker_name = serializers.CharField(read_only=True)

    class Meta:
        model = Policy
        fields = [
            "id",
            "PolicyID",
            "PolicyNumber",
            "PolicyTypeCode",
            "LineTypeCode",
            "DepartmentCode",
            "StatusCode",
            "Description",
            "EffectiveDate",
            "ExpirationDate",
            "EstimatedPremium",
            "IssuingCompanyLookupCode",
            "PremiumPayableLookupCode",
            "SyncStatus",
            "SyncTimestamp",
            "client",
            "client_name",
            "broker_name",
        ]


class PolicyWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Policy
        fields = [
            "AccountID",
            "AgencyCode",
            "BranchCode",
            "DepartmentCode",
            "Description",
            "EffectiveDate",
            "ExpirationDate",
            "EstimatedPremium",
            "EstimatedCommission",
            "IsProspectivePolicy",
            "IssuingCompanyLookupCode",
            "IssuingLocationCode",
            "LineTypeCode",
            "PolicyID",
            "PolicyNumber",
            "PolicyTypeCode",
            "PremiumPayableLookupCode",
            "PremiumPayableTypeCode",
            "ProfitCenterCode",
            "Source",
            "StatusCode",
            "client",
        ]


class PolicyDetailSerializer(serializers.ModelSerializer):
    client = ClientSlimSerializer(read_only=True)
    billing_mode_options = BillingModeOptionSerializer(source="billingmodeoption_set", many=True, read_only=True)

    class Meta:
        model = Policy
        fields = [
            "id",
            "AccountID",
            "AgencyCode",
            "AgencyCommissionAmount",
            "AgencyCommissionPercent",
            "AgencyCommissionType",
            "BranchCode",
            "DepartmentCode",
            "Description",
            "EffectiveDate",
            "ExpirationDate",
            "EstimatedCommission",
            "EstimatedPremium",
            "EstimatedMonthlyCommission",
            "EstimatedMonthlyPremium",
            "IsProspectivePolicy",
            "IssuingCompanyLookupCode",
            "IssuingLocationCode",
            "LineEstimatedCommission",
            "LineEstimatedPremium",
            "LineTypeCode",
            "PolicyID",
            "PolicyNumber",
            "PolicyTypeCode",
            "PremiumPayableLookupCode",
            "PremiumPayableTypeCode",
            "ProfitCenterCode",
            "Source",
            "StatusCode",
            "Timestamp",
            "PolicyGUID",
            "SyncStatus",
            "SyncTimestamp",
            "SyncMessage",
            "CreatedOn",
            "client",
            "billing_mode_options",
        ]


class PolicyRelatedDataSerializer(serializers.Serializer):
    policy_activity_count = serializers.IntegerField()
    endorsement_request_count = serializers.IntegerField()
    line_count = serializers.IntegerField()
    activity_count = serializers.IntegerField()
    attachment_count = serializers.IntegerField()
    policy_activities = PolicyActivitySlimSerializer(many=True)
    endorsement_requests = EndorsementRequestSlimSerializer(many=True)
    lines = LineSlimSerializer(many=True)
    activities = ActivitySlimSerializer(many=True)
    attachments = AttachmentSlimSerializer(many=True)
