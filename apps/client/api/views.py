from django.db.models import Count, IntegerField, OuterRef, Q, Subquery
from django.db.models.expressions import RawSQL
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.client.models import Client
from apps.policy.models import Policy, BORSubmission, DocumentRequest
from apps.marketedpolicy.models import CLSubmission, MarketedPolicy
from apps.activity.models import PolicyActivity

from .filters import ClientFilterSet
from apps.access_control.rest_permissions import HasFeaturePermission
from .pagination import ClientPagination
from .serializers import (
    ClientDetailSerializer,
    ClientListSerializer,
    ClientRelatedDataSerializer,
    ClientWriteSerializer,
    BORSubmissionSlimSerializer,
    CLSubmissionSlimSerializer,
    DocumentRequestSlimSerializer,
    MarketedPolicySlimSerializer,
    PolicyActivitySlimSerializer,
    PolicySlimSerializer,
)


class ClientViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = ClientPagination
    filterset_class = ClientFilterSet
    search_fields = [
        "AccountName",
        "BusinessName",
        "ClientLookupCode",
        "PrimaryContactEmail",
        "PrimaryContactFirst",
        "PrimaryContactLast",
        "broker__AccountName",
        "broker__LookupCode",
    ]
    ordering_fields = ["id", "AccountName", "BusinessName", "ClientID", "CreatedOn", "SyncStatus", "IsProspectFlag", "broker__AccountName", "broker_name", "policy_count"]
    ordering = ["-id"]

    def get_queryset(self):
        broker_name_subq = RawSQL(
            """SELECT b0."AccountName"
            FROM "broker_broker" b0
            INNER JOIN "client_relationshipitem" ri ON ri."RelatedAccountLookupCode" = b0."LookupCode"
            INNER JOIN "client_relationships" r ON ri."Relationships_id" = r."id"
            INNER JOIN "client_categorieshistoryvalue" chv ON r."CategoriesHistoryValue_id" = chv."id"
            WHERE chv."Client_id" = "client_client"."id"
            LIMIT 1""",
            []
        )

        if self.action == "list":
            # policy_count via a correlated Subquery (not Count(join)) so the queryset
            # has no GROUP BY. That lets DRF pagination's count() collapse to a plain
            # SELECT COUNT(*) and drop the broker_name RawSQL from the count entirely,
            # which is the difference between a ~1.8s and a ~0.04s count on every load.
            policy_count_subq = Coalesce(
                Subquery(
                    Policy.objects.filter(client=OuterRef("pk"))
                    .order_by()
                    .values("client")
                    .annotate(c=Count("*"))
                    .values("c"),
                    output_field=IntegerField(),
                ),
                0,
            )
            return Client.objects.annotate(
                broker_name=broker_name_subq,
                policy_count=policy_count_subq,
            )

        queryset = (
            Client.objects.select_related("broker", "CreatedBy")
            .annotate(
                broker_name=broker_name_subq,
                policy_count=Count("policy", distinct=True),
                marketed_policy_count=Count("marketedpolicy", distinct=True),
                cl_submission_count=Count("clsubmission", distinct=True),
            )
            .distinct()
        )

        return queryset.prefetch_related(
            "accountvalue_set__address_set",
            "accountvalue_set__allstructuresselectedoption_set",
            "accountvalue_set__structure_set__agencystructureitem_set",
            "billingvalue_set__billingmodeoption_set",
            "servicingcontacts_set__servicingroleitem_set",
            "categorieshistoryvalue_set__relationships_set__relationshipitem_set",
            "categorieshistoryvalue_set__agencydefinedcategories_set__agencydefinedcodeitem_set",
            "confidentialclientaccessvalue_set__confidentialclientaccessallselectedoption_set",
            "employeebenefitsvalue_set",
            "formatoption_set",
            "inactivateoption_set",
        )

    def get_serializer_class(self):
        if self.action == "list":
            return ClientListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return ClientWriteSerializer
        return ClientDetailSerializer

    def perform_create(self, serializer):
        serializer.save(CreatedBy=self.request.user)

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_client(self, request, pk=None):
        client = self.get_object()
        serializer = ClientWriteSerializer(client, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_serializer = ClientDetailSerializer(client, context={"request": request})
        return Response(response_serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-lookup/(?P<lookup_code>[^/.]+)")
    def by_lookup(self, request, lookup_code=None):
        client = get_object_or_404(self.get_queryset(), ClientLookupCode=lookup_code)
        serializer = ClientDetailSerializer(client, context={"request": request})
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path=r"by-client-id/(?P<client_id>\d+)")
    def by_client_id(self, request, client_id=None):
        client = get_object_or_404(self.get_queryset(), ClientID=client_id)
        serializer = ClientDetailSerializer(client, context={"request": request})
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        client = self.get_object()

        policies = Policy.objects.filter(client=client).order_by("-id")[:25]
        marketed_policies = MarketedPolicy.objects.filter(client=client).order_by("-id")[:25]
        cl_submissions = CLSubmission.objects.filter(
            Q(client=client) | Q(client_name__iexact=client.AccountName)
        ).order_by("-created_at")[:25]
        bor_submissions = BORSubmission.objects.filter(Client=client).order_by("-created_at")[:25]
        document_requests = DocumentRequest.objects.filter(Client=client).order_by("-created_at")[:25]
        policy_activities = PolicyActivity.objects.filter(Client=client).order_by("-id")[:25]

        payload = {
            "policy_count": Policy.objects.filter(client=client).count(),
            "marketed_policy_count": MarketedPolicy.objects.filter(client=client).count(),
            "cl_submission_count": CLSubmission.objects.filter(Q(client=client) | Q(client_name__iexact=client.AccountName)).count(),
            "bor_submission_count": BORSubmission.objects.filter(Client=client).count(),
            "document_request_count": DocumentRequest.objects.filter(Client=client).count(),
            "policy_activity_count": PolicyActivity.objects.filter(Client=client).count(),
            "policies": PolicySlimSerializer(policies, many=True).data,
            "marketed_policies": MarketedPolicySlimSerializer(marketed_policies, many=True).data,
            "cl_submissions": CLSubmissionSlimSerializer(cl_submissions, many=True).data,
            "bor_submissions": BORSubmissionSlimSerializer(bor_submissions, many=True).data,
            "document_requests": DocumentRequestSlimSerializer(document_requests, many=True).data,
            "policy_activities": PolicyActivitySlimSerializer(policy_activities, many=True).data,
        }

        serializer = ClientRelatedDataSerializer(payload)
        return Response(serializer.data)
