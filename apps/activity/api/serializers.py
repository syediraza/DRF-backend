from rest_framework import serializers

from apps.activity.models import (
    AccountServicingContactItem,
    Activity,
    CloseDetailValue,
    DetailValue,
    NoteItem,
    Notes,
    PolicyActivity,
    ServicingContacts,
    StatusOption,
    TaskItem,
    TaskNotes,
    Tasks,
    WhoOwnerOption,
)
from apps.attachments.models import AttachedToItem, AttachedTos, Attachment, FileDetailItem, Files
from apps.client.api.serializers import ClientSlimSerializer, PolicySlimSerializer


class StatusOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusOption
        fields = ["id", "OptionName", "Value"]


class NoteItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = NoteItem
        fields = ["id", "AccessLevel", "Flag", "NoteID", "NoteText"]


class NotesSerializer(serializers.ModelSerializer):
    note_items = NoteItemSerializer(source="noteitem_set", many=True, read_only=True)

    class Meta:
        model = Notes
        fields = ["id", "note_items"]


class DetailValueSerializer(serializers.ModelSerializer):
    notes_groups = NotesSerializer(source="notes_set", many=True, read_only=True)

    class Meta:
        model = DetailValue
        fields = [
            "id",
            "ContactName",
            "ContactNumberEmail",
            "ContactVia",
            "FollowUpEndDate",
            "FollowUpStartDate",
            "ReminderDate",
            "IssuingCompanyLookupCode",
            "PremiumPayableLookupCode",
            "Amount",
            "notes_groups",
        ]


class TaskNotesSerializer(serializers.ModelSerializer):
    note_items = NoteItemSerializer(source="noteitem_set", many=True, read_only=True)

    class Meta:
        model = TaskNotes
        fields = ["id", "note_items"]


class TaskItemSerializer(serializers.ModelSerializer):
    task_notes = TaskNotesSerializer(source="tasknotes_set", many=True, read_only=True)

    class Meta:
        model = TaskItem
        fields = [
            "id",
            "Description",
            "DueDate",
            "Owner",
            "OwnerType",
            "StartDate",
            "Status",
            "TaskID",
            "task_notes",
        ]


class TasksSerializer(serializers.ModelSerializer):
    task_items = TaskItemSerializer(source="taskitem_set", many=True, read_only=True)

    class Meta:
        model = Tasks
        fields = ["id", "task_items"]


class CloseDetailValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = CloseDetailValue
        fields = [
            "id",
            "ActualCost",
            "ClosedReason",
            "ClosedStatus",
            "Duration",
        ]


class AccountServicingContactItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountServicingContactItem
        fields = ["id", "Code", "EmailAddress", "Name", "ServicingRole"]


class ServicingContactsSerializer(serializers.ModelSerializer):
    contact_items = AccountServicingContactItemSerializer(
        source="accountservicingcontactitem_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = ServicingContacts
        fields = ["id", "contact_items"]


class WhoOwnerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WhoOwnerOption
        fields = ["id", "OptionName", "Value"]


class AttachedToItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttachedToItem
        fields = ["id", "AttachedToID", "AttachedToType", "Description", "Flag"]


class AttachedTosSerializer(serializers.ModelSerializer):
    attached_to_items = AttachedToItemSerializer(source="attachedtoitem_set", many=True, read_only=True)

    class Meta:
        model = AttachedTos
        fields = ["id", "attached_to_items"]


class FileDetailItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileDetailItem
        fields = ["id", "Extension", "FileName", "Length", "TicketName"]


class FilesSerializer(serializers.ModelSerializer):
    file_items = FileDetailItemSerializer(source="filedetailitem_set", many=True, read_only=True)

    class Meta:
        model = Files
        fields = ["id", "file_items"]


class AttachmentSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = [
            "id",
            "AttachmentID",
            "Description",
            "Folder",
            "AttachedDate",
            "ReceivedDate",
        ]


class ActivitySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = [
            "id",
            "ActivityID",
            "ActivityCode",
            "Description",
            "Priority",
            "EnteredDate",
            "AssociatedToType",
            "AssociatedToID",
        ]


class ActivityListSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(read_only=True)
    account_type_label = serializers.CharField(read_only=True)
    associated_to_name = serializers.CharField(read_only=True)
    associated_to_type_label = serializers.CharField(read_only=True)
    broker_name = serializers.CharField(read_only=True)
    client_affiliate_name = serializers.CharField(read_only=True)

    class Meta:
        model = Activity
        fields = [
            "id",
            "ActivityID",
            "ActivityCode",
            "AccountTypeCode",
            "AccountID",
            "AssociatedToType",
            "AssociatedToID",
            "Description",
            "Priority",
            "WhoOwnerCode",
            "EnteredDate",
            "LastUpdatedDate",
            "SyncStatus",
            "SyncTimestamp",
            "AttachmentsYesNo",
            "status_label",
            "account_type_label",
            "associated_to_name",
            "associated_to_type_label",
            "broker_name",
            "client_affiliate_name",
        ]


class ActivityWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = [
            "AccountID",
            "AccountTypeCode",
            "ActivityCode",
            "ActivityID",
            "AgencyCode",
            "AssociatedToID",
            "AssociatedToType",
            "BranchCode",
            "Description",
            "Priority",
            "WhoOwnerCode",
            "LineID",
        ]


class ActivityDetailSerializer(serializers.ModelSerializer):
    status_options = StatusOptionSerializer(source="statusoption_set", many=True, read_only=True)
    detail_values = DetailValueSerializer(source="detailvalue_set", many=True, read_only=True)
    task_groups = TasksSerializer(source="tasks_set", many=True, read_only=True)
    close_detail = CloseDetailValueSerializer(source="closedetailvalue_set", many=True, read_only=True)
    servicing_contact_groups = ServicingContactsSerializer(source="servicingcontacts_set", many=True, read_only=True)
    who_owner_options = WhoOwnerOptionSerializer(source="whoowneroption_set", many=True, read_only=True)

    class Meta:
        model = Activity
        fields = [
            "id",
            "ActivityID",
            "ActivityCode",
            "AccountTypeCode",
            "AccountID",
            "AgencyCode",
            "AssociatedToID",
            "AssociatedToType",
            "AssociatedToGUID",
            "BranchCode",
            "Description",
            "Priority",
            "WhoOwnerCode",
            "CategoryID",
            "EnteredDate",
            "LastUpdatedDate",
            "Timestamp",
            "LineID",
            "AttachmentsYesNo",
            "SyncStatus",
            "SyncTimestamp",
            "status_options",
            "detail_values",
            "task_groups",
            "close_detail",
            "servicing_contact_groups",
            "who_owner_options",
        ]


class ActivityRelatedDataSerializer(serializers.Serializer):
    attachment_count = serializers.IntegerField()
    task_count = serializers.IntegerField()
    detail_value_count = serializers.IntegerField()
    attachments = AttachmentSlimSerializer(many=True)
    task_groups = TasksSerializer(many=True)
    detail_values = DetailValueSerializer(many=True)


class PolicyActivityListSerializer(serializers.ModelSerializer):
    client = ClientSlimSerializer(read_only=True)
    policy = PolicySlimSerializer(read_only=True)

    class Meta:
        model = PolicyActivity
        fields = [
            "id",
            "ActivityCode",
            "ActivityID",
            "PolicyNumber",
            "RenewalPolicyNumber",
            "LineType",
            "PolicyType",
            "EffectiveDate",
            "ExpirationDate",
            "Premium",
            "TransactionType",
            "Status",
            "TransactionDate",
            "TransactionAmount",
            "ClientName",
            "ActionType",
            "ImportStatus",
            "ImportMessage",
            "client",
            "policy",
        ]


class PolicyActivityWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyActivity
        fields = [
            "ActivityCode",
            "PolicyNumber",
            "RenewalPolicyNumber",
            "LineType",
            "PolicyType",
            "EffectiveDate",
            "ExpirationDate",
            "Premium",
            "RenewalPremium",
            "CommissionRate",
            "CommissionAmount",
            "BillingType",
            "ClientName",
            "TransactionType",
            "Status",
            "TransactionDate",
            "TransactionAmount",
            "AgencyCode",
            "ProcessDate",
            "ClientID",
            "PolicyID",
            "Policy",
            "Client",
            "ActionType",
            "PPELookup",
            "ICOLookup",
        ]


class PolicyActivityDetailSerializer(serializers.ModelSerializer):
    client = ClientSlimSerializer(read_only=True)
    policy = PolicySlimSerializer(read_only=True)

    class Meta:
        model = PolicyActivity
        fields = [
            "id",
            "ActivityCode",
            "ActivityID",
            "PolicyNumber",
            "RenewalPolicyNumber",
            "LineType",
            "PolicyType",
            "EffectiveDate",
            "ExpirationDate",
            "Premium",
            "RenewalPremium",
            "CommissionRate",
            "CommissionAmount",
            "BillingType",
            "ClientName",
            "TransactionType",
            "Status",
            "TransactionDate",
            "TransactionAmount",
            "AgencyCode",
            "ProcessDate",
            "ClientID",
            "PolicyID",
            "ActionType",
            "PPELookup",
            "ICOLookup",
            "ImportStatus",
            "ImportMessage",
            "client",
            "policy",
        ]


class PolicyActivityRelatedDataSerializer(serializers.Serializer):
    client = ClientSlimSerializer(allow_null=True)
    policy = PolicySlimSerializer(allow_null=True)
