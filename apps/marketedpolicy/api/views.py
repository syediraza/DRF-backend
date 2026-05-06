from datetime import timedelta

from django.db.models import Count, Prefetch, Q
from django.utils import timezone
from rest_framework import viewsets



from apps.marketedpolicy.models import (
    CarrierResponse,
    CarrierSubmission,
    LineItem,
    LineItems,
    MarketedPolicy,
)

from .filters import MarketedPolicyFilterSet
from .pagination import MarketedPolicyPagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .serializers import MarketedPolicyDetailSerializer, MarketedPolicyListSerializer


class MarketedPolicyViewSet(viewsets.ReadOnlyModelViewSet):
    """List marketed policies with nested carrier submissions and responses."""

    permission_classes = [HasFeaturePermission]
    pagination_class = MarketedPolicyPagination
    filterset_class = MarketedPolicyFilterSet
    search_fields = [
        "Name",
        "Source",
        "TypeOfBusiness",
        "client__AccountName",
        "client__ClientLookupCode",
        "carriersubmission__CarrierSubmissionDescription",
        "carriersubmission__SubmissionStatus",
        "carriersubmission__carrierresponse__IssuingCompany",
        "carriersubmission__carrierresponse__PremiumPayable",
    ]
    ordering_fields = [
        "id",
        "MarketedPolicyID",
        "Name",
        "EffectiveDate",
        "ExpirationDate",
        "Timestamp",
        "SyncStatus",
        "SyncTimestamp",
        "submission_count",
        "response_count",
    ]
    ordering = ["-EffectiveDate", "-id"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return MarketedPolicyDetailSerializer
        return MarketedPolicyListSerializer

    def get_queryset(self):
        line_items_prefetch = Prefetch(
            "lineitems_set",
            queryset=LineItems.objects.prefetch_related(
                Prefetch("lineitem_set", queryset=LineItem.objects.all())
            ),
        )
        responses_prefetch = Prefetch(
            "carrierresponse_set",
            queryset=CarrierResponse.objects.prefetch_related(line_items_prefetch).order_by("-Timestamp", "-id"),
        )
        submissions_prefetch = Prefetch(
            "carriersubmission_set",
            queryset=CarrierSubmission.objects.prefetch_related(responses_prefetch).order_by("-Timestamp", "-id"),
        )

        queryset = (
            MarketedPolicy.objects.select_related("client")
            .prefetch_related(submissions_prefetch)
            .annotate(
                submission_count=Count("carriersubmission", distinct=True),
                response_count=Count("carriersubmission__carrierresponse", distinct=True),
            )
            .distinct()
        )

        if self.action == "list":
            scope = self.request.query_params.get("filter_scope", "active")
            if scope == "active":
                now = timezone.now()
                thirty_days_ago = now - timedelta(days=30)
                queryset = queryset.filter(
                    Q(ExpirationDate__gte=now)
                    | Q(ExpirationDate__lt=now, ExpirationDate__gte=thirty_days_ago)
                )

        return queryset
