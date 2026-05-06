from django.urls import path
from .report_views import (
    BORSubmissionReportViewSet,
    EndorsementRequestReportViewSet,
    DocumentRequestReportViewSet,
)

urlpatterns = [
    path(
        "bor-submissions/",
        BORSubmissionReportViewSet.as_view({"get": "list"}),
        name="report-bor-list",
    ),
    path(
        "bor-submissions/<int:pk>/",
        BORSubmissionReportViewSet.as_view({"get": "retrieve"}),
        name="report-bor-detail",
    ),
    path(
        "endorsements/",
        EndorsementRequestReportViewSet.as_view({"get": "list"}),
        name="report-endorsement-list",
    ),
    path(
        "endorsements/filter-options/",
        EndorsementRequestReportViewSet.as_view({"get": "filter_options"}),
        name="report-endorsement-filter-options",
    ),
    path(
        "endorsements/<int:pk>/",
        EndorsementRequestReportViewSet.as_view({"get": "retrieve"}),
        name="report-endorsement-detail",
    ),
    path(
        "documents/",
        DocumentRequestReportViewSet.as_view({"get": "list"}),
        name="report-document-list",
    ),
    path(
        "documents/<int:pk>/",
        DocumentRequestReportViewSet.as_view({"get": "retrieve"}),
        name="report-document-detail",
    ),
]
