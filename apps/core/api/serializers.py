from django.contrib.auth.models import Group, Permission
from django.db import transaction

from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.core.models import AffiliateUser, Employee, Role, User
from apps.core.services import link_affiliate_user


def _sync_access_roles(user, role_ids, *, assigned_by, request=None):
    """Sync a user's portal Admin Roles (AccessRole) to exactly ``role_ids``.

    Adds any requested-but-missing assignments and removes any current
    assignments no longer requested, writing GRANT/REVOKE audit entries.
    Only *active* roles can be newly assigned; a currently-assigned role is
    kept as long as it is still in the requested set (so inactive roles that
    the caller round-trips are never silently stripped).
    """
    from apps.access_control.audit import write_audit_log
    from apps.access_control.models import AccessAuditLog, AccessRole, UserAccessRole

    requested = {int(rid) for rid in (role_ids or [])}
    current = {
        ua.role_id: ua
        for ua in UserAccessRole.objects.select_related("role").filter(user=user)
    }
    addable = set(
        AccessRole.objects.filter(id__in=requested, is_active=True).values_list(
            "id", flat=True
        )
    )

    # Add roles that are requested, assignable (active), and not already present.
    for role_id in addable - set(current):
        role = AccessRole.objects.get(id=role_id)
        UserAccessRole.objects.get_or_create(
            user=user, role=role, defaults={"assigned_by": assigned_by}
        )
        write_audit_log(
            user=assigned_by,
            action=AccessAuditLog.ACTION_GRANT_ROLE,
            target_user=user,
            detail=f"Role: {role.name}",
            request=request,
        )

    # Remove current assignments that are no longer requested.
    for role_id in set(current) - requested:
        ua = current[role_id]
        write_audit_log(
            user=assigned_by,
            action=AccessAuditLog.ACTION_REVOKE_ROLE,
            target_user=user,
            detail=f"Role: {ua.role.name}",
            request=request,
        )
        ua.delete()


class RoleSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "Name"]


class AffiliateUserSummarySerializer(serializers.ModelSerializer):
    affiliate_id = serializers.IntegerField(source="Affiliate.id", read_only=True)
    affiliate_account_name = serializers.CharField(source="Affiliate.AccountName", read_only=True)
    affiliate_lookup_code = serializers.CharField(source="Affiliate.LookupCode", read_only=True)
    role = RoleSlimSerializer(read_only=True)

    class Meta:
        model = AffiliateUser
        fields = ["id", "affiliate_id", "affiliate_account_name", "affiliate_lookup_code", "role"]


class EmployeeSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "EpicUsername"]


class UserSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name"]


class UserListSerializer(serializers.ModelSerializer):
    employee_epic_username = serializers.CharField(
        source="employee.EpicUsername",
        read_only=True,
        allow_null=True,
    )
    has_affiliate_profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_active",
            "is_superuser",
            "date_joined",
            "last_login",
            "employee_epic_username",
            "has_affiliate_profile",
        ]

    def get_has_affiliate_profile(self, obj):
        annotated = getattr(obj, "has_affiliate", None)
        if annotated is not None:
            return bool(annotated)
        return AffiliateUser.objects.filter(User_id=obj.id).exists()


class GroupSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]


class UserDetailSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    groups = GroupSlimSerializer(many=True, read_only=True)
    role = serializers.SerializerMethodField()
    access_roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_active",
            "is_superuser",
            "date_joined",
            "last_login",
            "avatar_url",
            "groups",
            "role",
            "access_roles",
        ]

    def get_avatar_url(self, obj):
        img = obj.avatar
        if img and hasattr(img, "url"):
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(img.url)
            return img.url
        return None

    def get_role(self, obj):
        try:
            au = obj.affiliateuser
            if au and au.Role:
                return {"id": au.Role.id, "Name": au.Role.Name}
        except AffiliateUser.DoesNotExist:
            pass
        return None

    def get_access_roles(self, obj):
        """Portal Admin Roles (AccessRole) currently assigned to this user."""
        return [
            {"id": ua.role.id, "name": ua.role.name, "slug": ua.role.slug}
            for ua in obj.access_roles.select_related("role").all()
        ]


class UserWriteSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        max_length=254,
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                lookup="iexact",
                message="A user with that email already exists.",
            )
        ],
    )
    password = serializers.CharField(write_only=True, required=False, allow_blank=False)
    groups = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    role = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    affiliate = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    # Portal Admin Roles (AccessRole) to assign — used for staff users.
    access_roles = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_active",
            "is_superuser",
            "password",
            "groups",
            "role",
            "affiliate",
            "access_roles",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        groups = validated_data.pop("groups", None)
        role_id = validated_data.pop("role", None)
        affiliate_id = validated_data.pop("affiliate", None)
        access_roles = validated_data.pop("access_roles", None)
        password = validated_data.pop("password", None)
        request = self.context.get("request")
        reviewer = getattr(request, "user", None)

        with transaction.atomic():
            user = User(**validated_data)
            if password:
                user.set_password(password)
            else:
                user.set_unusable_password()
            user.save()

            if groups is not None:
                user.groups.set(Group.objects.filter(id__in=groups))

            # Shared with the invitation-approval flow (apps.core.services).
            au = link_affiliate_user(user, affiliate_id=affiliate_id, role_id=role_id)

            # Portal Admin Roles (staff users).
            if access_roles is not None:
                _sync_access_roles(
                    user, access_roles, assigned_by=reviewer, request=request
                )

            # No password supplied -> email a self-service activation link instead
            # of the admin setting/sharing a password.
            if not password:
                from apps.onboarding.services import provision_activation_invite

                provision_activation_invite(
                    user,
                    reviewer=reviewer,
                    affiliate=(au.Affiliate if au else None),
                    submitted_by=reviewer,
                )

        return user

    def update(self, instance, validated_data):
        groups = validated_data.pop("groups", None)
        role_id = validated_data.pop("role", None)
        access_roles = validated_data.pop("access_roles", None)
        password = validated_data.pop("password", None)
        request = self.context.get("request")
        reviewer = getattr(request, "user", None)

        # Atomic so a mid-sync failure can't leave partially-applied role changes
        # (mirrors create()).
        with transaction.atomic():
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            if password:
                instance.set_password(password)
            instance.save()

            if groups is not None:
                instance.groups.set(Group.objects.filter(id__in=groups))

            # Portal Admin Roles (staff users) — set-based sync of AccessRole assignments.
            if access_roles is not None:
                _sync_access_roles(
                    instance, access_roles, assigned_by=reviewer, request=request
                )

            if role_id is not None:
                try:
                    au = instance.affiliateuser
                except AffiliateUser.DoesNotExist:
                    au = None
                if au:
                    try:
                        au.Role = Role.objects.get(id=role_id) if role_id else None
                        au.save()
                    except Role.DoesNotExist:
                        pass

        return instance


class UserRelatedDataSerializer(serializers.Serializer):
    employee_count = serializers.IntegerField()
    affiliate_profile_count = serializers.IntegerField()
    employee = EmployeeSummarySerializer(allow_null=True)
    affiliate_profile = AffiliateUserSummarySerializer(allow_null=True)


class EmployeeListSerializer(serializers.ModelSerializer):
    user = UserSlimSerializer(read_only=True)

    class Meta:
        model = Employee
        fields = ["id", "EpicUsername", "user"]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    user = UserDetailSerializer(read_only=True)

    class Meta:
        model = Employee
        fields = ["id", "EpicUsername", "user"]


class EmployeeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["EpicUsername", "user"]

    def validate_user(self, value):
        if value is None:
            return value
        from apps.core.models import Employee
        qs = Employee.objects.filter(user=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This user is already linked to another employee.")
        return value


class EmployeeRelatedDataSerializer(serializers.Serializer):
    affiliate_profile = AffiliateUserSummarySerializer(allow_null=True)


class RoleListSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ["id", "Name", "user_count"]

    def get_user_count(self, obj):
        return getattr(obj, "user_count", 0) or AffiliateUser.objects.filter(Role=obj).count()


class RoleDetailSerializer(serializers.ModelSerializer):
    affiliate_users = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ["id", "Name", "affiliate_users"]

    def get_affiliate_users(self, obj):
        users = AffiliateUser.objects.select_related("Affiliate", "User").filter(Role=obj)[:50]
        return AffiliateUserSummarySerializer(users, many=True).data


class PermissionSlimSerializer(serializers.ModelSerializer):
    content_type_name = serializers.CharField(source="content_type.model", read_only=True)
    content_type_app = serializers.CharField(source="content_type.app_label", read_only=True)

    class Meta:
        model = Permission
        fields = ["id", "name", "codename", "content_type_name", "content_type_app"]


class GroupListSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ["id", "name", "user_count"]

    def get_user_count(self, obj):
        return getattr(obj, "user_count", 0) or obj.user_set.count()


class GroupDetailSerializer(serializers.ModelSerializer):
    permissions = PermissionSlimSerializer(many=True, read_only=True)
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ["id", "name", "permissions", "user_count"]

    def get_user_count(self, obj):
        return obj.user_set.count()


