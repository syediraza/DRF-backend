from django.urls import path
from .report_views import (
    PLAffiliateSubmissionReportViewSet,
    ConciergeRequestReportViewSet,
)

urlpatterns = [
    path(
        "pl-submissions/",
        PLAffiliateSubmissionReportViewSet.as_view({"get": "list"}),
        name="report-pl-list",
    ),
    path(
        "pl-submissions/<int:pk>/",
        PLAffiliateSubmissionReportViewSet.as_view({"get": "retrieve"}),
        name="report-pl-detail",
    ),
    path(
        "concierge/",
        ConciergeRequestReportViewSet.as_view({"get": "list"}),
        name="report-concierge-list",
    ),
    path(
        "concierge/<int:pk>/",
        ConciergeRequestReportViewSet.as_view({"get": "retrieve"}),
        name="report-concierge-detail",
    ),
]
