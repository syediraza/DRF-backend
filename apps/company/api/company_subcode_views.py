from django.utils import timezone
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend

from apps.company.models import Subcode, SubcodeType, SubcodeStatus

from .serializers import SubcodeSerializer, SubcodeWriteSerializer, SubcodeTypeSerializer, SubcodeStatusSerializer
from .pagination import CompanyPagination
from apps.access_control.rest_permissions import HasFeaturePermission


class SubcodeViewSet(viewsets.ModelViewSet):
    queryset = Subcode.objects.select_related(
        "Company", "Type", "Status", "Affiliate", "CreatedBy", "UpdatedBy", "ConfirmedBy"
    ).all()
    permission_classes = [HasFeaturePermission]
    pagination_class = CompanyPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["Code", "States", "Notes", "Company__AccountName"]
    ordering_fields = [
        "id",
        "Code",
        "Active",
        "Company__AccountName",
        "Type__Type",
        "Status__Status",
        "Affiliate__AccountName",
        "CreatedOn",
    ]
    ordering = ["-id"]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self):
        if self.action in ("create", "partial_update", "update"):
            return SubcodeWriteSerializer
        return SubcodeSerializer

    def perform_create(self, serializer):
        serializer.save(CreatedBy=self.request.user)

    def perform_update(self, serializer):
        serializer.save(UpdatedBy=self.request.user, UpdatedOn=timezone.now())


class SubcodeTypeViewSet(viewsets.ModelViewSet):
    queryset = SubcodeType.objects.all()
    serializer_class = SubcodeTypeSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = CompanyPagination
    http_method_names = ["get", "post", "patch", "delete"]


class SubcodeStatusViewSet(viewsets.ModelViewSet):
    queryset = SubcodeStatus.objects.all()
    serializer_class = SubcodeStatusSerializer
    permission_classes = [HasFeaturePermission]
    pagination_class = CompanyPagination
    http_method_names = ["get", "post", "patch", "delete"]
