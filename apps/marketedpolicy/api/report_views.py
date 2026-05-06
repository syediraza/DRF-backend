from rest_framework import viewsets
from apps.access_control.rest_permissions import HasFeaturePermission

from apps.marketedpolicy.models import CLSubmission
from .report_serializers import CLSubmissionReportSerializer
from .pagination import MarketedPolicyPagination


class CLSubmissionReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CLSubmission.objects.select_related(
        "affiliate", "client", "submission_type", "industry_type", "activity"
    ).all()
    serializer_class = CLSubmissionReportSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = MarketedPolicyPagination
    filterset_fields = ["status_of_policy", "is_draft", "affiliate"]
    search_fields = [
        "agency_name", "client_name", "agency_contact_email",
        "affiliate__AccountName", "client__AccountName",
        "submission_type__Name", "industry_type__Name",
        "activity__Description",
    ]
    ordering_fields = [
        "id", "created_at", "agency_name", "client_name",
        "status_of_policy", "submission_type__Name", "industry_type__Name",
    ]
    ordering = ["-created_at"]
