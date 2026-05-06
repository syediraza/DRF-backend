from rest_framework import viewsets
from apps.access_control.rest_permissions import HasFeaturePermission

from apps.activity.models import PLAffiliateSubmission, ConciergeRequest
from .report_serializers import (
    PLAffiliateSubmissionReportSerializer,
    ConciergeRequestReportSerializer,
)
from .pagination import ActivityPagination


class PLAffiliateSubmissionReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PLAffiliateSubmission.objects.select_related(
        "agency", "activity", "submitted_by",
        "requestor", "coverage", "homeowners",
        "personalauto", "driver", "vehicle", "additionalinfo",
    ).all()
    serializer_class = PLAffiliateSubmissionReportSerializer
    permission_classes = [HasFeaturePermission]
    # PLAffiliateSubmission has no seeded model codename; gate on its seeded
    # sibling (held by the report-viewing roles) to avoid a superuser-only lockout.
    access_permission = 'activity.plaffiliateformconfig.view'
    pagination_class = ActivityPagination
    filterset_fields = ["is_draft", "agency", "coverage__coverage_type"]
    search_fields = [
        "agency__AccountName",
        "coverage__insured_first_name",
        "coverage__insured_last_name",
        "coverage__coverage_type",
    ]
    ordering_fields = [
        "id", "created_at", "is_draft",
        "agency__AccountName", "coverage__coverage_type",
        "coverage__insured_first_name",
    ]
    ordering = ["-created_at"]


class ConciergeRequestReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ConciergeRequest.objects.select_related(
        "agency", "activity", "submitted_by"
    ).all()
    serializer_class = ConciergeRequestReportSerializer
    permission_classes = [HasFeaturePermission]
    # ConciergeRequest has no seeded model codename; gate on its seeded sibling
    # (held by the report-viewing roles) to avoid a superuser-only lockout.
    access_permission = 'activity.conciergeformconfig.view'
    pagination_class = ActivityPagination
    filterset_fields = ["question_type", "agency"]
    search_fields = ["agency_name", "client_name", "agency_contact_email", "agency__AccountName"]
    ordering_fields = [
        "id", "created_at", "agency_name",
        "client_name", "question_type",
    ]
    ordering = ["-created_at"]
