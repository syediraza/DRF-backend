from django.urls import path
from .report_views import CLSubmissionReportViewSet

urlpatterns = [
    path(
        "cl-submissions/",
        CLSubmissionReportViewSet.as_view({"get": "list"}),
        name="report-cl-list",
    ),
    path(
        "cl-submissions/<int:pk>/",
        CLSubmissionReportViewSet.as_view({"get": "retrieve"}),
        name="report-cl-detail",
    ),
]
