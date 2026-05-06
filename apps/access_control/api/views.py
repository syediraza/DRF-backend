"""
RBAC management API.

All write paths run through the privilege-escalation guards in services.py and
write AccessAuditLog rows. Enforcement summary:

  * role CRUD ............... admin.manage_roles
  * attach/detach perms ..... admin.manage_permissions + SUBSET guard
                              (may only grant a permission you hold yourself)
  * assign/unassign role .... admin.manage_roles + can_assign_role SUBSET guard
  * permission catalog ...... any of manage_roles / manage_permissions / access_control
  * audit log ............... admin.access_control

System roles (is_system) are ARC-owned: their permission sets cannot be edited
and they cannot be deleted here, regardless of the caller (superuser included).
"""

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.access_control import services
from apps.access_control.audit import log_role_change, write_audit_log
from apps.access_control.models import (
    AccessAuditLog,
    AccessRole,
    AccessRolePermission,
    FeaturePermission,
    UserAccessRole,
)
from apps.access_control.rest_permissions import HasFeaturePermission
from apps.core.api.pagination import CorePagination

from .serializers import (
    AccessAuditLogSerializer,
    AccessRoleSerializer,
    AccessRoleWriteSerializer,
    FeaturePermissionSerializer,
    UserAccessRoleSerializer,
    UserRoleAssignmentsSerializer,
)

CATALOG_READ = ('admin.manage_roles', 'admin.manage_permissions', 'admin.access_control')


class FeaturePermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only catalog of grantable permissions (ARC owns the rows)."""

    permission_classes = [HasFeaturePermission]
    access_permission = CATALOG_READ  # any-of
    pagination_class = CorePagination
    serializer_class = FeaturePermissionSerializer
    search_fields = ['codename', 'name', 'description', 'category']
    ordering_fields = ['codename', 'category', 'name']
    ordering = ['category', 'name']

    def get_queryset(self):
        return FeaturePermission.objects.filter(is_active=True)


class AccessRoleViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_roles'
    # Permission mutation is the escalation surface -> require manage_permissions.
    access_permissions = {
        'add_permissions': 'admin.manage_permissions',
        'remove_permissions': 'admin.manage_permissions',
    }
    pagination_class = CorePagination
    filterset_fields = ['is_system', 'is_active']
    search_fields = ['name', 'slug', 'description']
    ordering_fields = ['name', 'slug', 'is_system', 'is_active']
    ordering = ['name']

    def get_queryset(self):
        return AccessRole.objects.prefetch_related('permissions').all()

    def get_serializer_class(self):
        if self.action in {'create', 'update', 'partial_update'}:
            return AccessRoleWriteSerializer
        return AccessRoleSerializer

    def perform_destroy(self, instance):
        if instance.is_system:
            raise PermissionDenied('System roles cannot be deleted.')
        write_audit_log(
            user=self.request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f'Deleted role {instance.slug}',
            request=self.request,
        )
        instance.delete()

    # -- permission attach/detach ----------------------------------------
    def _resolve_permissions(self, request):
        ids = request.data.get('permission_ids')
        if not isinstance(ids, list) or not ids:
            raise ValidationError({'permission_ids': 'Provide a non-empty list of ids.'})
        perms = list(FeaturePermission.objects.filter(id__in=ids, is_active=True))
        found = {p.id for p in perms}
        missing = [i for i in ids if i not in found]
        if missing:
            raise ValidationError({'permission_ids': f'Unknown/inactive ids: {missing}'})
        return perms

    @action(detail=True, methods=['post'], url_path='permissions')
    def add_permissions(self, request, pk=None):
        role = self.get_object()
        if role.is_system:
            raise PermissionDenied('Cannot modify permissions of a system role.')
        perms = self._resolve_permissions(request)

        # SUBSET GUARD: a non-superuser may only grant permissions they hold.
        if not services.is_true_superuser(request.user):
            held = services.get_user_permission_codenames(request.user)
            over = sorted(p.codename for p in perms if p.codename not in held)
            if over:
                write_audit_log(
                    user=request.user,
                    action=AccessAuditLog.ACTION_PERMISSION_DENIED,
                    detail=f'Attempted to grant unheld permissions to {role.slug}: {over}',
                    request=request,
                )
                raise PermissionDenied(
                    f'You cannot grant permissions you do not hold: {over}'
                )

        with transaction.atomic():
            for p in perms:
                AccessRolePermission.objects.get_or_create(role=role, permission=p)
        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f'Granted to {role.slug}: {sorted(p.codename for p in perms)}',
            request=request,
        )
        role.refresh_from_db()
        return Response(AccessRoleSerializer(role).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='permissions/remove')
    def remove_permissions(self, request, pk=None):
        role = self.get_object()
        if role.is_system:
            raise PermissionDenied('Cannot modify permissions of a system role.')
        perms = self._resolve_permissions(request)
        with transaction.atomic():
            AccessRolePermission.objects.filter(
                role=role, permission__in=perms
            ).delete()
        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f'Revoked from {role.slug}: {sorted(p.codename for p in perms)}',
            request=request,
        )
        role.refresh_from_db()
        return Response(AccessRoleSerializer(role).data, status=status.HTTP_200_OK)


class UserAccessRoleViewSet(viewsets.ModelViewSet):
    """Assign / unassign access roles to users (subset-guarded)."""

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_roles'
    pagination_class = CorePagination
    serializer_class = UserAccessRoleSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']
    filterset_fields = ['user', 'role']
    search_fields = ['user__username', 'user__email', 'role__name', 'assigned_by__username']
    ordering_fields = ['assigned_at', 'user__username', 'role__name', 'assigned_by__username']
    ordering = ['-assigned_at']

    def get_queryset(self):
        return UserAccessRole.objects.select_related('user', 'role', 'assigned_by')

    def perform_create(self, serializer):
        role = serializer.validated_data['role']
        target_user = serializer.validated_data['user']
        if not role.is_active:
            raise ValidationError({'role': 'Cannot assign an inactive role.'})
        # SUBSET GUARD: role's permissions must be a subset of the assigner's.
        if not services.can_assign_role(self.request.user, role):
            write_audit_log(
                user=self.request.user,
                action=AccessAuditLog.ACTION_PERMISSION_DENIED,
                target_user=target_user,
                detail=f'Attempted to assign non-subset role {role.slug}',
                request=self.request,
            )
            raise PermissionDenied(
                'You cannot assign a role granting permissions you do not hold.'
            )
        instance = serializer.save(assigned_by=self.request.user)
        log_role_change(self.request, target_user, role.name, granted=True)
        return instance

    def perform_destroy(self, instance):
        log_role_change(self.request, instance.user, instance.role.name, granted=False)
        instance.delete()

    @action(detail=False, methods=['get'], url_path='assignable-roles')
    def assignable_roles(self, request):
        """Roles the caller is permitted to assign (drives constrained UI)."""
        roles = services.assignable_roles(request.user)
        return Response(AccessRoleSerializer(roles, many=True).data)

    @action(detail=False, methods=['get'], url_path='users')
    def users(self, request):
        """Read-only: one row per user with all their assigned roles (roles[]).

        Paginates/searches/sorts at the USER level (not per assignment row).
        Purely additive — the create/delete endpoints above are unchanged.
        """
        User = get_user_model()
        qs = User.objects.filter(access_roles__isnull=False).distinct()

        # Filter: users holding a specific role (still returns their full role set).
        role_id = request.query_params.get('role')
        if role_id and str(role_id).isdigit():
            qs = qs.filter(access_roles__role_id=int(role_id))

        # Search across username / email / assigned role name.
        search = request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(username__icontains=search)
                | Q(email__icontains=search)
                | Q(access_roles__role__name__icontains=search)
            )

        # User-level ordering (default: username). Strict whitelist of exact
        # tokens so crafted values like '--username' can't reach order_by().
        ordering = request.query_params.get('ordering') or 'username'
        if ordering not in {'username', '-username', 'email', '-email'}:
            ordering = 'username'
        qs = qs.distinct().order_by(ordering)

        # role_count/roles come from this prefetch — unaffected by the filters above.
        qs = qs.prefetch_related('access_roles__role', 'access_roles__assigned_by')

        page = self.paginate_queryset(qs)
        target = page if page is not None else qs
        data = UserRoleAssignmentsSerializer(target, many=True).data
        if page is not None:
            return self.get_paginated_response(data)
        return Response(data)


class AccessAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.access_control'
    pagination_class = CorePagination
    serializer_class = AccessAuditLogSerializer
    filterset_fields = ['action', 'user', 'target_user']
    search_fields = ['detail', 'path', 'user__username', 'target_user__username']
    ordering_fields = ['created_at', 'action']
    ordering = ['-created_at']

    def get_queryset(self):
        return AccessAuditLog.objects.select_related('user', 'target_user')
