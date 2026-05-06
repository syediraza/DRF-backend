from rest_framework import viewsets

from apps.client.models import AccountValue

from .account_value_serializers import AccountValueSlimSerializer
from .pagination import ClientPagination
from .permissions import IsGlobalAdminClientUser


class AccountValueViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsGlobalAdminClientUser]
    pagination_class = ClientPagination
    serializer_class = AccountValueSlimSerializer
    queryset = AccountValue.objects.select_related("Client").all().order_by("Client__AccountName")
