from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.access_control.rest_permissions import HasFeaturePermission

from apps.policy.models import BORSubmission, EndorsementRequest, DocumentRequest
from .report_serializers import (
    BORSubmissionReportSerializer,
    EndorsementRequestReportSerializer,
    DocumentRequestReportSerializer,
)
from .pagination import PolicyPagination


class BORSubmissionReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BORSubmission.objects.select_related(
        "Affiliate", "Client", "Activity", "User"
    ).all()
    serializer_class = BORSubmissionReportSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = PolicyPagination
    filterset_fields = ["LinesOfBOR", "BusinessType", "Affiliate"]
    search_fields = ["AgencyName", "InsuredName", "AgencyContactEmail", "Affiliate__AccountName"]
    ordering_fields = [
        "id", "created_at", "AgencyName", "InsuredName",
        "LinesOfBOR", "BusinessType", "AgencyContactEmail",
    ]
    ordering = ["-created_at"]


class EndorsementRequestReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EndorsementRequest.objects.select_related(
        "Affiliate", "Client", "Policy", "Activity", "User"
    ).all()
    serializer_class = EndorsementRequestReportSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = PolicyPagination
    filterset_fields = ["CoverageType", "TypeOfChange", "Affiliate"]
    search_fields = ["AgencyContactEmail", "Affiliate__AccountName", "TypeOfChange", "CoverageType"]
    ordering_fields = [
        "id", "created_at", "TypeOfChange", "CoverageType",
        "Policy__PolicyNumber", "Affiliate__AccountName", "Client__AccountName",
    ]
    ordering = ["-created_at"]

    @action(detail=False, methods=["get"])
    def filter_options(self, request):
        qs = EndorsementRequest.objects.all()
        coverage_types = (
            qs.exclude(CoverageType__isnull=True)
            .exclude(CoverageType="")
            .values_list("CoverageType", flat=True)
            .distinct()
            .order_by("CoverageType")
        )
        type_of_changes = (
            qs.exclude(TypeOfChange__isnull=True)
            .exclude(TypeOfChange="")
            .values_list("TypeOfChange", flat=True)
            .distinct()
            .order_by("TypeOfChange")
        )
        return Response({
            "coverage_types": coverage_types,
            "type_of_changes": type_of_changes,
        })


class DocumentRequestReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DocumentRequest.objects.select_related(
        "Affiliate", "Activity", "User"
    ).all()
    serializer_class = DocumentRequestReportSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = PolicyPagination
    filterset_fields = ["Affiliate", "AgencyAccessConfirmation"]
    search_fields = ["AgencyName", "ClientName", "PolicyNumber", "Affiliate__AccountName", "AgencyAccessConfirmation"]
    ordering_fields = [
        "id", "created_at", "AgencyName", "ClientName", "PolicyNumber",
    ]
    ordering = ["-created_at"]
