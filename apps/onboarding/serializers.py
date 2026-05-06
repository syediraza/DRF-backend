from rest_framework import serializers

from apps.core.models import User, UserRequest

from .identity import resolve_request_identity


class UserRequestSerializer(serializers.ModelSerializer):
    """Read serializer for the admin review queue."""

    affiliate_name = serializers.CharField(
        source="Affiliate.AccountName", read_only=True, allow_null=True
    )
    submitted_by = serializers.SerializerMethodField()
    reviewed_by = serializers.SerializerMethodField()
    created_user_id = serializers.IntegerField(source="CreatedUser_id", read_only=True)
    # True when an *add* request's email already belongs to a user — so the UI can
    # flag it and disable Approve (it would otherwise fail server-side).
    existing_user = serializers.SerializerMethodField()
    # Resolved identity for display. For add these mirror the submitted fields;
    # for edit/remove they're derived from the existing target user (the form
    # only carries their email).
    display_name = serializers.SerializerMethodField()
    display_email = serializers.SerializerMethodField()
    display_role = serializers.SerializerMethodField()
    display_user_type = serializers.SerializerMethodField()

    class Meta:
        model = UserRequest
        fields = [
            "id",
            "RequestType",
            "Status",
            "affiliate_name",
            "AffiliateUserEmail",
            "FirstName",
            "LastName",
            "Email",
            "Role",
            "Title",
            "Phone",
            "Notes",
            "Timestamp",
            "ReviewedAt",
            "RejectionReason",
            "submitted_by",
            "reviewed_by",
            "created_user_id",
            "existing_user",
            "display_name",
            "display_email",
            "display_role",
            "display_user_type",
        ]

    def get_existing_user(self, obj):
        if obj.RequestType != "add" or not obj.Email:
            return False
        # Prefer a prefetched set from the viewset (avoids per-row queries);
        # fall back to a direct check when absent.
        existing = self.context.get("existing_emails")
        if existing is not None:
            return obj.Email.strip().lower() in existing
        return User.objects.filter(email__iexact=obj.Email.strip()).exists()

    def _user_label(self, user):
        if user is None:
            return None
        name = f"{user.first_name} {user.last_name}".strip()
        return {"id": user.id, "username": user.username, "name": name or user.username}

    def get_submitted_by(self, obj):
        return self._user_label(obj.User)

    def get_reviewed_by(self, obj):
        return self._user_label(obj.ReviewedBy)

    def _identity(self, obj):
        # Use the viewset's batched target-user map when available (edit/remove);
        # otherwise the resolver does its own lookup.
        target_users = self.context.get("target_users")
        target = None
        if target_users is not None and obj.RequestType != "add":
            key = (obj.AffiliateUserEmail or obj.Email or "").strip().lower()
            target = target_users.get(key)
        return resolve_request_identity(obj, target_user=target)

    def get_display_name(self, obj):
        ident = self._identity(obj)
        return ident["name"] or ident["email"]

    def get_display_email(self, obj):
        return self._identity(obj)["email"]

    def get_display_role(self, obj):
        return self._identity(obj)["role"]

    def get_display_user_type(self, obj):
        return self._identity(obj)["user_type"]


class RejectSerializer(serializers.Serializer):
    reason = serializers.CharField(allow_blank=False, max_length=2000)
