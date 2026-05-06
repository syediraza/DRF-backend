from rest_framework import serializers
from apps.policy.models import BORSubmission, EndorsementRequest, DocumentRequest


class BORSubmissionReportSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="Affiliate.AgencyName", read_only=True, default=None)
    client_name = serializers.CharField(source="Client.AccountName", read_only=True, default=None)
    activity_code = serializers.CharField(source="Activity.ActivityCode", read_only=True, default=None)
    submitter_email = serializers.CharField(source="User.email", read_only=True, default=None)
    insured_name = serializers.CharField(source="InsuredName", read_only=True)
    agency_name = serializers.CharField(source="AgencyName", read_only=True)
    agency_lookup_code = serializers.CharField(source="Affiliate.LookupCode", read_only=True, default=None)
    has_activity = serializers.BooleanField(source="Activity", read_only=True, default=False)
    activity_id = serializers.IntegerField(source="Activity.ActivityID", read_only=True, default=None)
    activity_entered_date = serializers.DateTimeField(source="Activity.EnteredDate", read_only=True, default=None)
    activity_description = serializers.CharField(source="Activity.Description", read_only=True, default=None)
    activity_status = serializers.SerializerMethodField()
    submitter_name = serializers.SerializerMethodField()

    class Meta:
        model = BORSubmission
        fields = [
            "id", "AgencyName", "AgencyContactEmail", "LinesOfBOR",
            "InsuredName", "BusinessType", "IsWorkerCompensation",
            "IsPackageBOP", "IsManagementLiability", "MidtermRequest",
            "BOROnLetterhead", "BORSignedCorrectly", "OperationsDescription",
            "affiliate_name", "client_name", "has_activity", "activity_code",
            "submitter_email", "insured_name", "agency_name", "agency_lookup_code",
            "activity_id", "activity_entered_date", "activity_description",
            "activity_status", "submitter_name",
            "created_at", "updated_at",
        ]

    def get_submitter_name(self, obj):
        user = obj.User
        if user:
            return f"{user.first_name} {user.last_name}".strip() or user.email
        return None

    def get_activity_status(self, obj):
        activity = obj.Activity
        if activity:
            status_option = activity.statusoption_set.first()
            return status_option.OptionName if status_option else None
        return None


class EndorsementRequestReportSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True, default=None)
    client_name = serializers.CharField(source="Client.AccountName", read_only=True, default=None)
    policy_number = serializers.CharField(source="Policy.PolicyNumber", read_only=True, default=None)
    has_activity = serializers.BooleanField(source="Activity", read_only=True, default=False)
    activity_code = serializers.CharField(source="Activity.ActivityCode", read_only=True, default=None)
    submitter_email = serializers.CharField(source="User.email", read_only=True, default=None)

    class Meta:
        model = EndorsementRequest
        fields = [
            "id", "TypeOfChange", "EndorsementDateRequested", "CoverageType",
            "RequestEndorsementType", "AgencyContactEmail", "JobSiteAddress",
            "CancellationMethod", "ReasonForCancellation",
            "affiliate_name", "client_name", "policy_number",
            "has_activity", "activity_code", "submitter_email", "created_at",
        ]


class DocumentRequestReportSerializer(serializers.ModelSerializer):
    affiliate_name = serializers.CharField(source="Affiliate.AgencyName", read_only=True, default=None)
    has_activity = serializers.BooleanField(source="Activity", read_only=True, default=False)
    activity_code = serializers.CharField(source="Activity.ActivityCode", read_only=True, default=None)
    submitter_email = serializers.CharField(source="User.email", read_only=True, default=None)

    class Meta:
        model = DocumentRequest
        fields = [
            "id", "AgencyName", "AgencyContactEmail", "ClientName",
            "PolicyNumber", "LossRuns", "Endorsement",
            "CurrentDeclarationsPage", "FutureRenewalDeclarationsPage",
            "CancellationNotice", "ReinstatementNotice", "BillingInfo",
            "ClaimInfo", "AuditInfo", "Other", "OtherDocument", "LossRunDetails",
            "affiliate_name", "has_activity", "activity_code",
            "submitter_email", "created_at", "updated_at",
        ]
