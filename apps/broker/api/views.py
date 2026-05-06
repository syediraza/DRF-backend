from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.activity.models import PolicyActivity
from apps.broker.models import Broker
from apps.client.models import Client
from apps.marketedpolicy.models import CLSubmission, MarketedPolicy
from apps.policy.models import BORSubmission, DocumentRequest, Policy

from .filters import BrokerFilterSet
from .pagination import BrokerPagination
from apps.access_control.rest_permissions import HasFeaturePermission
from apps.client.api.serializers import (
    BORSubmissionSlimSerializer,
    CLSubmissionSlimSerializer,
    DocumentRequestSlimSerializer,
    MarketedPolicySlimSerializer,
    PolicyActivitySlimSerializer,
    PolicySlimSerializer,
)
from .serializers import (
    BrokerDetailSerializer,
    BrokerListSerializer,
    BrokerLookupSerializer,
    BrokerRelatedDataSerializer,
    BrokerWriteSerializer,
    ClientSlimSerializer,
)


class BrokerViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = BrokerPagination
    filterset_class = BrokerFilterSet
    search_fields = [
        "AccountName",
        "BusinessName",
        "LookupCode",
        "PrimaryContactEmail",
        "PrimaryContactFirst",
        "PrimaryContactLast",
        "client__AccountName",
        "client__ClientLookupCode",
    ]
    ordering_fields = ["id", "AccountName", "LookupCode", "BusinessName", "PrimaryContactEmail", "BrokerID", "ActivationStatus", "SyncStatus", "SyncTimestamp", "client_count", "policy_count"]
    ordering = ["-id"]

    def _is_lookup(self):
        return (
            self.action in {"list", "retrieve"}
            and self.request.query_params.get("view") == "lookup"
        )

    def get_queryset(self):
        if self._is_lookup():
            # Lightweight dropdown mode: no annotations/prefetch/distinct, and scope
            # search to the two lightweight fields (set before filter_queryset runs).
            self.search_fields = ["AccountName", "LookupCode"]
            return (
                Broker.objects
                .filter(accountingvalue__CommissionPayable=True)
                .only("id", "AccountName", "LookupCode")
                .distinct()
            )

        queryset = (
            Broker.objects.annotate(
                client_count=Count("client", distinct=True),
                policy_count=Count("client__policy", distinct=True),
                marketed_policy_count=Count("client__marketedpolicy", distinct=True),
                cl_submission_affiliate_count=Count("clsubmission", distinct=True),
                cl_submission_client_count=Count("client__clsubmission", distinct=True),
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
            "accountingvalue_set__internalagencyexternalbrokeroption_set",
            "billingvalue_set",
            "categorieshistoryvalue_set__relationshipitems_set__relationshipitem_set",
            "categorieshistoryvalue_set__agencydefinedcategoryitems_set__agencydefinedcodeitem_set",
            "complianceidentificationnumbersvalue_set__identificationnumberitems_set__identificationnumberitem_set__statusoption_set",
            "brokerinformation_set",
            "agency_codes",
            "broker_notes",
            "avatar_profile",
        )

    def get_serializer_class(self):
        if self._is_lookup():
            return BrokerLookupSerializer
        if self.action == "list":
            return BrokerListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return BrokerWriteSerializer
        return BrokerDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_broker(self, request, pk=None):
        broker = self.get_object()
        serializer = BrokerWriteSerializer(broker, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_serializer = BrokerDetailSerializer(broker, context={"request": request})
        return Response(response_serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-lookup/(?P<lookup_code>[^/.]+)")
    def by_lookup(self, request, lookup_code=None):
        broker = get_object_or_404(self.get_queryset(), LookupCode=lookup_code)
        serializer = BrokerDetailSerializer(broker, context={"request": request})
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-broker-id/(?P<epic_broker_id>\d+)")
    def by_broker_id(self, request, epic_broker_id=None):
        broker = get_object_or_404(self.get_queryset(), BrokerID=epic_broker_id)
        serializer = BrokerDetailSerializer(broker, context={"request": request})
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        broker = self.get_object()

        clients = Client.objects.filter(broker=broker).order_by("-id")
        policies = Policy.objects.filter(client__broker=broker).order_by("-id")[:25]
        marketed_policies = MarketedPolicy.objects.filter(client__broker=broker).order_by("-id")[:25]
        cl_submissions = (
            CLSubmission.objects.filter(Q(affiliate=broker) | Q(client__broker=broker))
            .distinct()
            .order_by("-created_at")[:25]
        )
        bor_submissions = (
            BORSubmission.objects.filter(Q(Affiliate=broker) | Q(Client__broker=broker))
            .distinct()
            .order_by("-created_at")[:25]
        )
        document_requests = (
            DocumentRequest.objects.filter(Q(Affiliate=broker) | Q(Client__broker=broker))
            .distinct()
            .order_by("-created_at")[:25]
        )
        policy_activities = PolicyActivity.objects.filter(Client__broker=broker).order_by("-id")[:25]

        payload = {
            "client_count": clients.count(),
            "policy_count": Policy.objects.filter(client__broker=broker).count(),
            "marketed_policy_count": MarketedPolicy.objects.filter(client__broker=broker).count(),
            "cl_submission_count": CLSubmission.objects.filter(
                Q(affiliate=broker) | Q(client__broker=broker)
            )
            .distinct()
            .count(),
            "bor_submission_count": BORSubmission.objects.filter(
                Q(Affiliate=broker) | Q(Client__broker=broker)
            )
            .distinct()
            .count(),
            "document_request_count": DocumentRequest.objects.filter(
                Q(Affiliate=broker) | Q(Client__broker=broker)
            )
            .distinct()
            .count(),
            "policy_activity_count": PolicyActivity.objects.filter(Client__broker=broker).count(),
            "clients": ClientSlimSerializer(clients[:25], many=True).data,
            "policies": PolicySlimSerializer(policies, many=True).data,
            "marketed_policies": MarketedPolicySlimSerializer(marketed_policies, many=True).data,
            "cl_submissions": CLSubmissionSlimSerializer(cl_submissions, many=True).data,
            "bor_submissions": BORSubmissionSlimSerializer(bor_submissions, many=True).data,
            "document_requests": DocumentRequestSlimSerializer(document_requests, many=True).data,
            "policy_activities": PolicyActivitySlimSerializer(policy_activities, many=True).data,
        }

        serializer = BrokerRelatedDataSerializer(payload)
        return Response(serializer.data)
