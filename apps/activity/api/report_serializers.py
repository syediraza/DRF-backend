from rest_framework import serializers
from apps.activity.models import PLAffiliateSubmission, ConciergeRequest


def _section_to_dict(obj, exclude=("id", "submission")):
    if obj is None:
        return None
    data = {}
    for field in obj._meta.fields:
        name = field.name
        if name in exclude:
            continue
        value = getattr(obj, name, None)
        if value is None or value == "" or value == [] or value == {}:
            continue
        if hasattr(value, "strftime"):
            value = value.strftime("%m/%d/%Y")
            data[name] = value
        elif isinstance(value, dict):
            parts = []
            for k, v in value.items():
                if v is not None and v != "":
                    parts.append(f"{k}: {v}")
            if parts:
                data[name] = "; ".join(parts)
        elif isinstance(value, (list, tuple)):
            flat = [str(v) for v in value if v is not None and v != ""]
            if flat:
                data[name] = ", ".join(flat)
        elif hasattr(value, "_meta"):
            data[name] = str(value) if value else None
        else:
            data[name] = value
    return data


class PLAffiliateSubmissionReportSerializer(serializers.ModelSerializer):
    agency_name = serializers.CharField(source="agency.AccountName", read_only=True, default=None)
    agency_lookup_code = serializers.CharField(source="agency.LookupCode", read_only=True, default=None)
    coverage_type = serializers.CharField(source="coverage.coverage_type", read_only=True, default=None)
    insured_name = serializers.SerializerMethodField()
    has_activity = serializers.BooleanField(source="activity", read_only=True, default=False)
    activity_code = serializers.CharField(source="activity.ActivityCode", read_only=True, default=None)
    activity_id = serializers.IntegerField(source="activity.ActivityID", read_only=True, default=None)
    activity_entered_date = serializers.DateTimeField(source="activity.EnteredDate", read_only=True, default=None)
    activity_description = serializers.CharField(source="activity.Description", read_only=True, default=None)
    activity_status = serializers.SerializerMethodField()
    submitter_name = serializers.SerializerMethodField()
    submitter_email = serializers.EmailField(source="submitted_by.email", read_only=True, default=None)
    has_attachments = serializers.SerializerMethodField()
    attachment_count = serializers.SerializerMethodField()
    activity_attachments = serializers.SerializerMethodField()
    sections = serializers.SerializerMethodField()

    class Meta:
        model = PLAffiliateSubmission
        fields = [
            "id", "is_draft", "agency_name", "agency_lookup_code",
            "coverage_type", "insured_name",
            "has_activity", "activity_code", "activity_id",
            "activity_entered_date", "activity_description",
            "activity_status",
            "submitter_name", "submitter_email",
            "has_attachments", "attachment_count", "activity_attachments",
            "sections", "created_at", "updated_at",
        ]

    def get_insured_name(self, obj):
        coverage = getattr(obj, "coverage", None)
        if coverage and coverage.insured_first_name:
            return f"{coverage.insured_first_name} {coverage.insured_last_name or ''}".strip()
        return None

    def get_submitter_name(self, obj):
        user = obj.submitted_by
        if user:
            return f"{user.first_name} {user.last_name}".strip() or user.email
        return None

    def get_activity_status(self, obj):
        activity = obj.activity
        if activity:
            status_option = activity.statusoption_set.first()
            return status_option.OptionName if status_option else None
        return None

    def get_has_attachments(self, obj):
        return self.get_attachment_count(obj) > 0

    def get_attachment_count(self, obj):
        activity = obj.activity
        if not activity or not activity.ActivityID:
            return 0
        from apps.attachments.models import AttachedToItem
        return AttachedToItem.objects.filter(
            AttachedToType="Activity",
            AttachedToID=activity.ActivityID,
        ).count()

    def get_activity_attachments(self, obj):
        activity = obj.activity
        if not activity or not activity.ActivityID:
            return []
        from apps.attachments.models import Attachment
        qs = Attachment.objects.filter(
            attachedtos__attachedtoitem__AttachedToType="Activity",
            attachedtos__attachedtoitem__AttachedToID=activity.ActivityID,
        ).prefetch_related(
            "files_set__filedetailitem_set",
        ).distinct()
        result = []
        for att in qs:
            files = []
            for fgroup in att.files_set.all():
                for fi in fgroup.filedetailitem_set.all():
                    if fi.FileName:
                        files.append({
                            "name": fi.FileName,
                            "extension": fi.Extension,
                            "size": fi.Length,
                        })
            result.append({
                "id": att.id,
                "attachment_id": att.AttachmentID,
                "description": att.Description,
                "folder": att.Folder,
                "summary": att.Summary,
                "attached_date": att.AttachedDate.strftime("%m/%d/%Y") if att.AttachedDate else None,
                "is_system_generated": att.IsSystemGenerated,
                "is_important": att.IsImportantPolicyDocument,
                "files": files,
            })
        return result

    def get_sections(self, obj):
        return {
            "requestor": _section_to_dict(getattr(obj, "requestor", None)),
            "coverage": _section_to_dict(getattr(obj, "coverage", None)),
            "homeowners": _section_to_dict(getattr(obj, "homeowners", None)),
            "personalauto": _section_to_dict(getattr(obj, "personalauto", None)),
            "driver": _section_to_dict(getattr(obj, "driver", None)),
            "vehicle": _section_to_dict(getattr(obj, "vehicle", None)),
            "additionalinfo": _section_to_dict(getattr(obj, "additionalinfo", None)),
        }


class ConciergeRequestReportSerializer(serializers.ModelSerializer):
    has_activity = serializers.BooleanField(source="activity", read_only=True, default=False)
    activity_code = serializers.CharField(source="activity.ActivityCode", read_only=True, default=None)
    submitter_email = serializers.EmailField(source="submitted_by.email", read_only=True, default=None)
    full_name = serializers.SerializerMethodField()
    insured_name = serializers.SerializerMethodField()
    agency_lookup_code = serializers.CharField(source="account_lookup_code", read_only=True, default=None)
    submitter_name = serializers.SerializerMethodField()

    class Meta:
        model = ConciergeRequest
        fields = [
            "id", "agency_name", "first_name", "last_name",
            "agency_contact_email", "question_type", "client_name",
            "account_lookup_code", "issue_description",
            "has_activity", "activity_code", "submitter_email",
            "submitter_name", "full_name", "insured_name",
            "agency_lookup_code", "created_at",
        ]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    def get_insured_name(self, obj):
        return obj.client_name or self.get_full_name(obj)

    def get_submitter_name(self, obj):
        user = obj.submitted_by
        if user:
            return f"{user.first_name} {user.last_name}".strip() or user.email
        return None
