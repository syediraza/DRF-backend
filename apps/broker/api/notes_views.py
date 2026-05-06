from rest_framework import viewsets

from apps.access_control.rest_permissions import HasFeaturePermission
from apps.broker.models import BrokerNotes

from .serializers import BrokerNotesSerializer


class BrokerNotesViewSet(viewsets.ModelViewSet):
    # Was unguarded (DRF default AllowAny); now RBAC-gated via auto-derived
    # broker.brokernotes.<action>.
    permission_classes = [HasFeaturePermission]
    serializer_class = BrokerNotesSerializer

    def get_queryset(self):
        return BrokerNotes.objects.filter(Broker_id=self.kwargs["broker_pk"])

    def perform_create(self, serializer):
        serializer.save(Broker_id=self.kwargs["broker_pk"])
