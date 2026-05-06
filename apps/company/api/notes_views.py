from rest_framework import viewsets

from apps.access_control.rest_permissions import HasFeaturePermission
from apps.company.models import CompanyNotes

from .serializers import CompanyNotesSerializer


class CompanyNotesViewSet(viewsets.ModelViewSet):
    # Was unguarded (DRF default AllowAny); now RBAC-gated via auto-derived
    # company.companynotes.<action>.
    permission_classes = [HasFeaturePermission]
    serializer_class = CompanyNotesSerializer

    def get_queryset(self):
        return CompanyNotes.objects.filter(Company_id=self.kwargs["company_pk"])

    def perform_create(self, serializer):
        serializer.save(Company_id=self.kwargs["company_pk"])
