from rest_framework import serializers, viewsets

from apps.core.models import ContactCategories

from .pagination import CorePagination
from .permissions import IsGlobalAdminCoreUser


class ContactCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactCategories
        fields = ["id", "Category", "Description"]


class ContactCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsGlobalAdminCoreUser]
    pagination_class = CorePagination
    queryset = ContactCategories.objects.all().order_by("Order")
    serializer_class = ContactCategorySerializer
