from rest_framework import serializers

from apps.access_control.models import (
    AccessAuditLog,
    AccessRole,
    FeaturePermission,
    UserAccessRole,
)


class FeaturePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeaturePermission
        fields = [
            'id', 'codename', 'name', 'category', 'description',
            'is_sensitive', 'is_active',
        ]
        read_only_fields = fields


class AccessRoleSerializer(serializers.ModelSerializer):
    """Read representation: role metadata + its active permissions."""

    permissions = FeaturePermissionSerializer(many=True, read_only=True)
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = AccessRole
        fields = [
            'id', 'slug', 'name', 'description', 'is_system', 'is_active',
            'permissions', 'permission_count', 'created_at', 'updated_at',
        ]
        read_only_fields = fields

    def get_permission_count(self, obj):
        return obj.permissions.filter(is_active=True).count()


class AccessRoleWriteSerializer(serializers.ModelSerializer):
    """
    Write serializer for role metadata only. ``is_system`` is never writable
    (ARC owns system roles); ``slug`` is settable on create but immutable after,
    since it is the seed key that ties a role to ARC's definition.
    """

    class Meta:
        model = AccessRole
        fields = ['id', 'slug', 'name', 'description', 'is_active']

    def validate_slug(self, value):
        if self.instance is not None and value != self.instance.slug:
            raise serializers.ValidationError('slug cannot be changed after creation.')
        return value


class UserAccessRoleSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_slug = serializers.CharField(source='role.slug', read_only=True)
    assigned_by_username = serializers.CharField(
        source='assigned_by.username', read_only=True, default=None
    )

    class Meta:
        model = UserAccessRole
        fields = [
            'id', 'user', 'user_username', 'role', 'role_name', 'role_slug',
            'assigned_at', 'assigned_by', 'assigned_by_username',
        ]
        read_only_fields = ['id', 'assigned_at', 'assigned_by']


class AssignedRoleSerializer(serializers.Serializer):
    """One role a user holds. `assignment_id` is the UserAccessRole row id (used
    to DELETE /assignments/<id>/); `id` is the AccessRole id (used to POST)."""

    assignment_id = serializers.IntegerField(source='id', read_only=True)
    id = serializers.IntegerField(source='role.id', read_only=True)
    name = serializers.CharField(source='role.name', read_only=True)
    slug = serializers.CharField(source='role.slug', read_only=True)
    is_active = serializers.BooleanField(source='role.is_active', read_only=True)
    assigned_at = serializers.DateTimeField(read_only=True)
    assigned_by = serializers.IntegerField(source='assigned_by_id', read_only=True, allow_null=True)
    assigned_by_username = serializers.CharField(
        source='assigned_by.username', read_only=True, default=None
    )


class UserRoleAssignmentsSerializer(serializers.Serializer):
    """Read-only: one row per user with ALL their access-role assignments.

    Expects a User instance whose `access_roles` (UserAccessRole rows) are
    prefetched with `role`/`assigned_by` so role_count/roles cause no extra
    queries. Complements — does not replace — UserAccessRoleSerializer.
    """

    user = serializers.IntegerField(source='id', read_only=True)
    username = serializers.CharField(read_only=True)
    email = serializers.CharField(read_only=True, allow_blank=True)
    role_count = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()

    def _assignments(self, obj):
        # Uses the prefetched relation; sort oldest-first for stable chip order.
        return sorted(obj.access_roles.all(), key=lambda a: a.assigned_at)

    def get_role_count(self, obj):
        return len(obj.access_roles.all())

    def get_roles(self, obj):
        return AssignedRoleSerializer(self._assignments(obj), many=True).data


class AccessAuditLogSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True, default=None)
    target_user_username = serializers.CharField(
        source='target_user.username', read_only=True, default=None
    )

    class Meta:
        model = AccessAuditLog
        fields = [
            'id', 'user', 'user_username', 'action', 'target_user',
            'target_user_username', 'detail', 'path', 'ip_address', 'created_at',
        ]
        read_only_fields = fields
