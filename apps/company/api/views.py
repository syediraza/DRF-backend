from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.company.models import Company, CompanyCoverage, CompanyNotification, Subcode

from .filters import CompanyFilterSet
from .pagination import CompanyPagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .serializers import (
    CompanyDetailSerializer,
    CompanyListSerializer,
    CompanyNotificationSlimSerializer,
    CompanyRelatedDataSerializer,
    CompanyCoverageSlimSerializer,
    CompanyWriteSerializer,
    SubcodeSlimSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = CompanyPagination
    filterset_class = CompanyFilterSet
    search_fields = [
        "AccountName",
        "BusinessName",
        "LookupCode",
        "PrimaryContactEmail",
        "PrimaryContactFirst",
        "PrimaryContactLast",
        "subcode__Code",
    ]
    ordering_fields = ["id", "AccountName", "LookupCode", "BusinessName", "PrimaryContactEmail", "CompanyID", "ActivationStatus", "Timestamp", "subcode_count"]
    ordering = ["-id"]

    def get_queryset(self):
        queryset = (
            Company.objects.annotate(
                subcode_count=Count("subcode", distinct=True),
                company_coverage_count=Count("companycoverage", distinct=True),
                company_notification_count=Count("companynotification", distinct=True),
            )
            .distinct()
        )

        if self.action == "list":
            return queryset.prefetch_related(
                "categorieshistoryvalue_set__relationshipitems_set__relationshipitem_set",
            )

        return queryset.prefetch_related(
            "accountvalue_set__address_set",
            "accountvalue_set__structureitems_set__accountstructureitem_set",
            "accountvalue_set__allstructuresselectedoption_set",
            "billingvalue_set__billingmodeoption_set",
            "categorieshistoryvalue_set__relationshipitems_set__relationshipitem_set",
            "categorieshistoryvalue_set__agencydefinedcategorieitems_set__agencydefinedcodeitem_set",
            "complianceidentificationnumbersvalue_set__identificationnumberitems_set__identificationnumberitem_set__statusoption_set",
            "companyinformation_set",
            "agency_codes",
            "company_notes",
        )

    def get_serializer_class(self):
        if self.action == "list":
            return CompanyListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return CompanyWriteSerializer
        return CompanyDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_company(self, request, pk=None):
        company = self.get_object()
        serializer = CompanyWriteSerializer(company, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_serializer = CompanyDetailSerializer(company, context={"request": request})
        return Response(response_serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-lookup/(?P<lookup_code>[^/.]+)")
    def by_lookup(self, request, lookup_code=None):
        company = get_object_or_404(self.get_queryset(), LookupCode=lookup_code)
        serializer = CompanyDetailSerializer(company, context={"request": request})
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-company-id/(?P<epic_company_id>\d+)")
    def by_company_id(self, request, epic_company_id=None):
        company = get_object_or_404(self.get_queryset(), CompanyID=epic_company_id)
        serializer = CompanyDetailSerializer(company, context={"request": request})
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        company = self.get_object()

        subcodes = Subcode.objects.filter(Company=company).select_related("Affiliate").order_by("-id")[:25]
        coverages = CompanyCoverage.objects.filter(Company=company).select_related("PolicyLineTypeCode").order_by("-id")[
            :25
        ]
        notifications = CompanyNotification.objects.filter(Company=company).order_by("-Created")[:25]

        payload = {
            "subcode_count": Subcode.objects.filter(Company=company).count(),
            "company_coverage_count": CompanyCoverage.objects.filter(Company=company).count(),
            "company_notification_count": CompanyNotification.objects.filter(Company=company).count(),
            "subcodes": SubcodeSlimSerializer(subcodes, many=True).data,
            "company_coverages": CompanyCoverageSlimSerializer(coverages, many=True).data,
            "company_notifications": CompanyNotificationSlimSerializer(notifications, many=True).data,
        }

        serializer = CompanyRelatedDataSerializer(payload)
        return Response(serializer.data)
