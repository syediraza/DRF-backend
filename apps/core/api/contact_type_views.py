from rest_framework import serializers, viewsets

from apps.core.models import ContactType

from .pagination import CorePagination
from .permissions import IsGlobalAdminCoreUser


class ContactTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactType
        fields = ["id", "name"]


class ContactTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsGlobalAdminCoreUser]
    pagination_class = CorePagination
    queryset = ContactType.objects.all().order_by("id")
    serializer_class = ContactTypeSerializer
