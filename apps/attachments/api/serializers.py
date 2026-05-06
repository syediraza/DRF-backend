from rest_framework import serializers

from apps.activity.api.serializers import ActivitySlimSerializer
from apps.activity.models import Activity
from apps.attachments.models import (
    AgencyStructureItem,
    AgencyStructures,
    AttachedToItem,
    AttachedTos,
    Attachment,
    FileDetailItem,
    Files,
)
from apps.client.api.serializers import ClientSlimSerializer
from apps.client.models import Client
from apps.client.api.serializers import PolicySlimSerializer
from apps.policy.models import Policy


class AttachedToItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttachedToItem
        fields = ["id", "AttachedToID", "AttachedToType", "Description", "Flag"]


class AttachedTosSerializer(serializers.ModelSerializer):
    attached_to_items = AttachedToItemSerializer(source="attachedtoitem_set", many=True, read_only=True)

    class Meta:
        model = AttachedTos
        fields = ["id", "attached_to_items"]


class AgencyStructureItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgencyStructureItem
        fields = ["id", "AgencyCode", "BranchCode", "DepartmentCode", "ProfitCenterCode"]


class AgencyStructuresSerializer(serializers.ModelSerializer):
    structure_items = AgencyStructureItemSerializer(source="agencystructureitem_set", many=True, read_only=True)

    class Meta:
        model = AgencyStructures
        fields = ["id", "structure_items"]


class FileDetailItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileDetailItem
        fields = ["id", "Extension", "FileName", "Length", "TicketName"]


class FilesSerializer(serializers.ModelSerializer):
    file_items = FileDetailItemSerializer(source="filedetailitem_set", many=True, read_only=True)

    class Meta:
        model = Files
        fields = ["id", "file_items"]


class AttachmentListSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(read_only=True)
    account_type_label = serializers.CharField(read_only=True)
    associated_to_name = serializers.CharField(read_only=True)
    associated_to_type_label = serializers.CharField(read_only=True)
    broker_name = serializers.CharField(read_only=True)

    class Meta:
        model = Attachment
        fields = [
            "id",
            "AttachmentID",
            "AccountID",
            "AccountTypeCode",
            "Description",
            "Folder",
            "Summary",
            "AttachedDate",
            "ReceivedDate",
            "IsInactive",
            "IsImportantPolicyDocument",
            "ClientAccessible",
            "SyncStatus",
            "SyncTimestamp",
            "file_name",
            "account_type_label",
            "associated_to_name",
            "associated_to_type_label",
            "broker_name",
        ]


class AttachmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = [
            "AccountID",
            "AccountTypeCode",
            "AttachmentID",
            "Comments",
            "Description",
            "Folder",
            "Summary",
            "SubFolder1",
            "SubFolder2",
            "SubFolder3",
            "SubFolder4",
            "SubFolder5",
            "ClientAccessible",
            "IsImportantPolicyDocument",
            "SecurityAccessLevelCode",
        ]


class AttachmentDetailSerializer(serializers.ModelSerializer):
    attached_to_groups = AttachedTosSerializer(source="attachedtos_set", many=True, read_only=True)
    file_groups = FilesSerializer(source="files_set", many=True, read_only=True)
    agency_structure_groups = AgencyStructuresSerializer(source="agencystructures_set", many=True, read_only=True)
    file_name = serializers.SerializerMethodField()
    file_names = serializers.SerializerMethodField()
    file_extension = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    preview_kind = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = [
            "id",
            "AttachmentID",
            "AccountID",
            "AccountTypeCode",
            "Comments",
            "Description",
            "Folder",
            "Summary",
            "SubFolder1",
            "SubFolder2",
            "SubFolder3",
            "SubFolder4",
            "SubFolder5",
            "AttachedDate",
            "ReceivedDate",
            "EditedDate",
            "InactiveDate",
            "IsInactive",
            "IsSystemGenerated",
            "IsImportantPolicyDocument",
            "ClientAccessible",
            "ClientAccessExpireOnDate",
            "SecurityAccessLevelCode",
            "GeneratedByCode",
            "InsertedByCode",
            "UpdatedByCode",
            "SyncStatus",
            "SyncTimestamp",
            "file_name",
            "file_names",
            "file_extension",
            "file_size",
            "preview_kind",
            "attached_to_groups",
            "file_groups",
            "agency_structure_groups",
        ]

    def get_file_extension(self, obj):
        from apps.attachments.api import file_services
        return file_services.resolve_extension(obj) or None

    def get_file_size(self, obj):
        from apps.attachments.api import file_services
        item = file_services.primary_file_item(obj)
        return item.Length if item else None

    def get_preview_kind(self, obj):
        from apps.attachments.api import file_services
        return file_services.preview_kind_for_attachment(obj)

    def get_file_names(self, obj):
        names = []
        for files in obj.files_set.all():
            for item in files.filedetailitem_set.all():
                if item.FileName:
                    names.append(item.FileName)
        return names

    def get_file_name(self, obj):
        file_names = self.get_file_names(obj)
        return file_names[0] if file_names else None


class AttachmentRelatedDataSerializer(serializers.Serializer):
    file_count = serializers.IntegerField()
    attached_to_count = serializers.IntegerField()
    linked_activity_count = serializers.IntegerField()
    account_activity_count = serializers.IntegerField()
    policy_count = serializers.IntegerField()
    client = ClientSlimSerializer(allow_null=True)
    policies = PolicySlimSerializer(many=True)
    activities = ActivitySlimSerializer(many=True)
    attached_to_groups = AttachedTosSerializer(many=True)
    file_groups = FilesSerializer(many=True)
