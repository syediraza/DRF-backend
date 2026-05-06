from django.db.models import Count
from django.shortcuts import get_object_or_404

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.activity.models import Activity, DetailValue, PolicyActivity, Tasks

from apps.policy.api.related_queries import attachments_for_activity
from .filters import ActivityFilterSet, PolicyActivityFilterSet
from .pagination import ActivityPagination
from .queries import annotate_activity_list_display
from apps.access_control.rest_permissions import HasFeaturePermission
from .serializers import (
    ActivityDetailSerializer,
    ActivityListSerializer,
    ActivityRelatedDataSerializer,
    ActivityWriteSerializer,
    AttachmentSlimSerializer,
    DetailValueSerializer,
    PolicyActivityDetailSerializer,
    PolicyActivityListSerializer,
    PolicyActivityRelatedDataSerializer,
    PolicyActivityWriteSerializer,
    TasksSerializer,
)


class ActivityViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = ActivityPagination
    filterset_class = ActivityFilterSet
    search_fields = [
        "ActivityCode",
        "Description",
        "WhoOwnerCode",
        "AssociatedToType",
    ]
    ordering_fields = [
        "id",
        "ActivityID",
        "ActivityCode",
        "Description",
        "WhoOwnerCode",
        "AssociatedToType",
        "Priority",
        "SyncStatus",
        "EnteredDate",
        "LastUpdatedDate",
        "SyncTimestamp",
        "broker_name",
        "client_affiliate_name",
    ]
    ordering = ["-EnteredDate"]

    def get_count_queryset(self):
        return Activity.objects.all()

    def get_queryset(self):
        if self.action == "list":
            return annotate_activity_list_display(Activity.objects.all())

        queryset = Activity.objects.annotate(task_count=Count("tasks", distinct=True))

        return queryset.prefetch_related(
            "statusoption_set",
            "detailvalue_set__notes_set__noteitem_set",
            "tasks_set__taskitem_set__tasknotes_set__noteitem_set",
            "closedetailvalue_set",
            "servicingcontacts_set__accountservicingcontactitem_set",
            "whoowneroption_set",
        )

    def get_serializer_class(self):
        if self.action == "list":
            return ActivityListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return ActivityWriteSerializer
        return ActivityDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_activity(self, request, pk=None):
        activity = self.get_object()
        serializer = ActivityWriteSerializer(activity, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(ActivityDetailSerializer(activity, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path=r"by-activity-id/(?P<epic_activity_id>\d+)")
    def by_activity_id(self, request, epic_activity_id=None):
        activity = get_object_or_404(self.get_queryset(), ActivityID=epic_activity_id)
        return Response(ActivityDetailSerializer(activity, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        activity = self.get_object()

        attachments = attachments_for_activity(activity).order_by("-AttachedDate")[:25]
        task_groups = Tasks.objects.filter(Activity=activity).prefetch_related(
            "taskitem_set__tasknotes_set__noteitem_set"
        )[:25]
        detail_values = DetailValue.objects.filter(Activity=activity).prefetch_related(
            "notes_set__noteitem_set"
        )[:25]

        payload = {
            "attachment_count": attachments_for_activity(activity).count(),
            "task_count": Tasks.objects.filter(Activity=activity).count(),
            "detail_value_count": DetailValue.objects.filter(Activity=activity).count(),
            "attachments": AttachmentSlimSerializer(attachments, many=True).data,
            "task_groups": TasksSerializer(task_groups, many=True).data,
            "detail_values": DetailValueSerializer(detail_values, many=True).data,
        }
        return Response(ActivityRelatedDataSerializer(payload).data)


class PolicyActivityViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = ActivityPagination
    filterset_class = PolicyActivityFilterSet
    search_fields = [
        "PolicyNumber",
        "RenewalPolicyNumber",
        "ClientName",
        "TransactionType",
        "ActivityCode",
    ]
    ordering_fields = ["id", "TransactionDate", "EffectiveDate", "ExpirationDate", "PolicyNumber"]
    ordering = ["-id"]

    def get_queryset(self):
        return PolicyActivity.objects.select_related("Policy", "Client").distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return PolicyActivityListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return PolicyActivityWriteSerializer
        return PolicyActivityDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_policy_activity(self, request, pk=None):
        policy_activity = self.get_object()
        serializer = PolicyActivityWriteSerializer(policy_activity, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(PolicyActivityDetailSerializer(policy_activity).data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        policy_activity = self.get_object()
        payload = {
            "client": policy_activity.Client,
            "policy": policy_activity.Policy,
        }
        return Response(PolicyActivityRelatedDataSerializer(payload).data)
