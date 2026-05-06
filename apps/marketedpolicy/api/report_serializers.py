from rest_framework import serializers
from apps.marketedpolicy.models import CLSubmission


class CLSubmissionReportSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="affiliate.AgencyName", read_only=True, default=None)
    client_name = serializers.CharField(source="client.AccountName", read_only=True, default=None)
    submission_type_name = serializers.CharField(source="submission_type.Name", read_only=True, default=None)
    industry_type_name = serializers.CharField(source="industry_type.Name", read_only=True, default=None)
    has_activity = serializers.BooleanField(source="activity", read_only=True, default=False)
    activity_code = serializers.CharField(source="activity.ActivityCode", read_only=True, default=None)

    class Meta:
        model = CLSubmission
        fields = [
            "id", "agency_name", "agency_contact_email", "client_name",
            "company_fein", "status_of_policy", "policy_effective_date",
            "quote_need_by", "expiring_premium", "requested_premium",
            "submission_notes", "is_draft",
            "affiliate_name", "submission_type_name", "industry_type_name",
            "has_activity", "activity_code", "created_at",
        ]
