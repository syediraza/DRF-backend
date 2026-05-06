from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.line.models import Line
from apps.policy.models import EndorsementRequest, Policy
from apps.activity.models import PolicyActivity

from .filters import PolicyFilterSet
from .pagination import PolicyPagination
from .queries import annotate_policy_list_names
from apps.access_control.rest_permissions import HasFeaturePermission
from .related_queries import activities_for_policy, attachments_for_policy
from .serializers import (
    ActivitySlimSerializer,
    AttachmentSlimSerializer,
    EndorsementRequestSlimSerializer,
    LineSlimSerializer,
    PolicyActivitySlimSerializer,
    PolicyDetailSerializer,
    PolicyListSerializer,
    PolicyRelatedDataSerializer,
    PolicyWriteSerializer,
)


class PolicyViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = PolicyPagination
    filterset_class = PolicyFilterSet
    search_fields = [
        "PolicyNumber",
        "Description",
        "client__AccountName",
        "client__ClientLookupCode",
        "client__broker__AccountName",
        "client__broker__LookupCode",
        "IssuingCompanyLookupCode",
        "PremiumPayableLookupCode",
    ]
    ordering_fields = [
        "id",
        "PolicyNumber",
        "PolicyTypeCode",
        "StatusCode",
        "EffectiveDate",
        "ExpirationDate",
        "EstimatedPremium",
        "SyncStatus",
        "SyncTimestamp",
        "CreatedOn",
        "client_name",
        "broker_name",
    ]
    ordering = ["-id"]

    def get_count_queryset(self):
        """Plain queryset for pagination count (avoids list annotations)."""
        return Policy.objects.all()

    def get_queryset(self):
        if self.action == "list":
            return annotate_policy_list_names(
                Policy.objects.select_related("client", "client__broker")
            )

        return (
            Policy.objects.select_related("client", "client__broker", "CreatedBy")
            .annotate(
                policy_activity_count=Count("policyactivity", distinct=True),
                endorsement_request_count=Count("endorsementrequest", distinct=True),
                line_count=Count("line", distinct=True),
            )
            .prefetch_related("billingmodeoption_set")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return PolicyListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return PolicyWriteSerializer
        return PolicyDetailSerializer

    def perform_create(self, serializer):
        serializer.save(CreatedBy=self.request.user)

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_policy(self, request, pk=None):
        policy = self.get_object()
        serializer = PolicyWriteSerializer(policy, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(PolicyDetailSerializer(policy, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path=r"by-policy-number/(?P<policy_number>[^/.]+)")
    def by_policy_number(self, request, policy_number=None):
        policy = get_object_or_404(self.get_queryset(), PolicyNumber=policy_number)
        return Response(PolicyDetailSerializer(policy, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path=r"by-policy-id/(?P<epic_policy_id>\d+)")
    def by_policy_id(self, request, epic_policy_id=None):
        policy = get_object_or_404(self.get_queryset(), PolicyID=epic_policy_id)
        return Response(PolicyDetailSerializer(policy, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        policy = self.get_object()

        policy_activities = PolicyActivity.objects.filter(Policy=policy).order_by("-id")[:25]
        endorsement_requests = EndorsementRequest.objects.filter(Policy=policy).order_by("-created_at")[:25]
        lines = Line.objects.filter(Policy=policy).order_by("-id")[:25]
        activities = activities_for_policy(policy).order_by("-EnteredDate")[:25]
        attachments = attachments_for_policy(policy).order_by("-AttachedDate")[:25]

        payload = {
            "policy_activity_count": PolicyActivity.objects.filter(Policy=policy).count(),
            "endorsement_request_count": EndorsementRequest.objects.filter(Policy=policy).count(),
            "line_count": Line.objects.filter(Policy=policy).count(),
            "activity_count": activities_for_policy(policy).count(),
            "attachment_count": attachments_for_policy(policy).count(),
            "policy_activities": PolicyActivitySlimSerializer(policy_activities, many=True).data,
            "endorsement_requests": EndorsementRequestSlimSerializer(endorsement_requests, many=True).data,
            "lines": LineSlimSerializer(lines, many=True).data,
            "activities": ActivitySlimSerializer(activities, many=True).data,
            "attachments": AttachmentSlimSerializer(attachments, many=True).data,
        }
        return Response(PolicyRelatedDataSerializer(payload).data)
