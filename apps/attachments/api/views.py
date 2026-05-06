from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.activity.models import Activity
from apps.attachments.models import Attachment
from apps.client.models import Client
from apps.policy.models import Policy

from apps.policy.api.related_queries import activities_for_account
from . import file_services
from .filters import AttachmentFilterSet
from .pagination import AttachmentPagination
from .queries import annotate_attachment_list_display
from apps.access_control.rest_permissions import HasFeaturePermission
from .serializers import (
    AttachmentDetailSerializer,
    AttachmentListSerializer,
    AttachmentRelatedDataSerializer,
    AttachmentWriteSerializer,
)


class AttachmentViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    pagination_class = AttachmentPagination
    filterset_class = AttachmentFilterSet
    search_fields = [
        "Description",
        "Summary",
        "Folder",
        "Comments",
        "files__filedetailitem__FileName",
    ]
    ordering_fields = [
        "id",
        "AttachmentID",
        "Description",
        "Folder",
        "file_name",
        "AccountTypeCode",
        "SyncStatus",
        "AttachedDate",
        "ReceivedDate",
        "EditedDate",
        "SyncTimestamp",
        "broker_name",
        "associated_to_name",
        "associated_to_type_label",
    ]
    ordering = ["-AttachedDate"]

    def get_count_queryset(self):
        include_inactive = self.request.query_params.get("is_inactive") is not None
        return Attachment.all_objects if include_inactive else Attachment.objects.all()

    def get_queryset(self):
        include_inactive = self.request.query_params.get("is_inactive") is not None
        base = Attachment.all_objects if include_inactive else Attachment.objects

        if self.action == "list":
            return annotate_attachment_list_display(base.all())

        return base.prefetch_related(
            "attachedtos_set__attachedtoitem_set",
            "files_set__filedetailitem_set",
            "agencystructures_set__agencystructureitem_set",
        )

    def get_serializer_class(self):
        if self.action == "list":
            return AttachmentListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return AttachmentWriteSerializer
        return AttachmentDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_attachment(self, request, pk=None):
        attachment = self.get_object()
        serializer = AttachmentWriteSerializer(attachment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AttachmentDetailSerializer(attachment, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path=r"by-attachment-id/(?P<epic_attachment_id>\d+)")
    def by_attachment_id(self, request, epic_attachment_id=None):
        attachment = get_object_or_404(
            Attachment.all_objects,
            AttachmentID=epic_attachment_id,
        )
        return Response(AttachmentDetailSerializer(attachment, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        attachment = self.get_object()

        attached_tos = attachment.attachedtos_set.prefetch_related("attachedtoitem_set").all()
        file_groups = attachment.files_set.prefetch_related("filedetailitem_set").all()

        policy_ids = set()
        activity_ids = set()
        for group in attached_tos:
            for item in group.attachedtoitem_set.all():
                if item.AttachedToType and "policy" in item.AttachedToType.lower() and item.AttachedToID:
                    policy_ids.add(item.AttachedToID)
                if item.AttachedToType and "activity" in item.AttachedToType.lower() and item.AttachedToID:
                    activity_ids.add(item.AttachedToID)

        policies = Policy.objects.filter(PolicyID__in=policy_ids).order_by("-id")[:25]
        activities = Activity.objects.filter(ActivityID__in=activity_ids).order_by("-EnteredDate")[:25]

        client = None
        if attachment.AccountTypeCode == "CUST" and attachment.AccountID:
            client = Client.objects.filter(ClientID=attachment.AccountID).first()

        account_activity_qs = activities_for_account(
            attachment.AccountTypeCode,
            attachment.AccountID,
        )
        account_activities = account_activity_qs.order_by("-EnteredDate")[:25]

        payload = {
            "file_count": attachment.files_set.count(),
            "attached_to_count": sum(g.attachedtoitem_set.count() for g in attached_tos),
            "linked_activity_count": activities.count(),
            "account_activity_count": account_activity_qs.count() if attachment.AccountID else 0,
            "policy_count": policies.count(),
            "client": client,
            "policies": policies,
            "activities": list(activities) + list(account_activities),
            "attached_to_groups": attached_tos,
            "file_groups": file_groups,
        }
        return Response(AttachmentRelatedDataSerializer(payload).data)

    @action(detail=True, methods=["get"], url_path="download")
    def download(self, request, pk=None):
        attachment = self.get_object()
        return file_services.build_download_response(attachment)

    @action(detail=True, methods=["get"], url_path="preview")
    def preview(self, request, pk=None):
        attachment = self.get_object()
        return file_services.build_preview_response(attachment)
