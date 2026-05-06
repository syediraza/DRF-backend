from rest_framework import viewsets

from apps.core.models import ServiceChargeCategory, ServiceChargeDefinition

from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .service_charge_serializers import (
    ServiceChargeCategorySlimSerializer,
    ServiceChargeDefinitionSerializer,
)


class ServiceChargeCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'servicechargecategory')
    pagination_class = CorePagination
    queryset = ServiceChargeCategory.objects.all()
    serializer_class = ServiceChargeCategorySlimSerializer
    search_fields = ["category"]
    ordering_fields = ["id", "category"]
    ordering = ["category"]


class ServiceChargeDefinitionViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'servicechargedefinition')
    pagination_class = CorePagination
    queryset = ServiceChargeDefinition.objects.select_related("category").all()
    serializer_class = ServiceChargeDefinitionSerializer
    filterset_fields = ["category"]
    search_fields = ["type", "subtype", "category__category"]
    ordering_fields = ["id", "category__category", "type", "subtype", "cost"]
    ordering = ["category__category", "type", "subtype"]

