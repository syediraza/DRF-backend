"""
Global-admin API for configuring affiliate-dashboard access.

Affiliate features are ordinary ``auth.Permission`` rows (app_label
``affiliate_access``, seeded by ARC). ARC's dashboard enforces them via
``has_perm``; here an admin toggles which groups grant which feature. The toggle
is deliberately single-permission and additive/subtractive so it never disturbs
a group's other (non-affiliate) permissions — unlike the full-replace
``GroupWriteSerializer``.

Gated on ``admin.manage_users`` (affiliate access is user/access administration)
and every change is written to ``AccessAuditLog`` — group-permission edits were
previously unaudited.
"""

from django.contrib.auth.models import Group, Permission
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access_control.audit import write_audit_log
from apps.access_control.models import AccessAuditLog
from apps.access_control.rest_permissions import HasFeaturePermission

from .affiliate_features import (
    APP_LABEL,
    CATALOG_CODENAMES,
    CATEGORY_BY_CODE,
    ORDER_BY_CODE,
)
from .permissions import ADMIN_GROUPS


def _is_staff_group(name):
    """Internal Panorama staff groups are managed by admin RBAC, not here."""
    return name in ADMIN_GROUPS


def _feature_perms():
    return Permission.objects.filter(content_type__app_label=APP_LABEL)


def _group_feature_codes(group):
    return sorted(
        group.permissions.filter(content_type__app_label=APP_LABEL)
        .values_list('codename', flat=True)
    )


class AffiliateAccessMatrixView(APIView):
    """GET the full Group x affiliate-feature matrix."""

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'

    def get(self, request):
        perms = sorted(
            _feature_perms(), key=lambda p: ORDER_BY_CODE.get(p.codename, 999)
        )
        features = [
            {
                'id': p.id,
                'codename': p.codename,
                'name': p.name,
                'category': CATEGORY_BY_CODE.get(p.codename, 'Other'),
            }
            for p in perms
        ]
        groups = [
            {'id': g.id, 'name': g.name, 'features': _group_feature_codes(g)}
            for g in Group.objects.exclude(name__in=ADMIN_GROUPS).order_by('name')
        ]
        return Response({'features': features, 'groups': groups})


class AffiliateAccessGroupFeatureView(APIView):
    """POST to grant/revoke ONE affiliate feature on ONE group."""

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'

    def post(self, request, group_id):
        codename = request.data.get('codename')
        enabled = request.data.get('enabled')

        if codename not in CATALOG_CODENAMES:
            return Response({'error': 'Unknown affiliate feature codename.'},
                            status=status.HTTP_400_BAD_REQUEST)
        if not isinstance(enabled, bool):
            return Response({'error': "'enabled' must be a boolean."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            return Response({'error': 'Group not found.'},
                            status=status.HTTP_404_NOT_FOUND)
        if _is_staff_group(group.name):
            return Response({'error': 'Internal staff groups are managed separately.'},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            perm = _feature_perms().get(codename=codename)
        except Permission.DoesNotExist:
            return Response({'error': 'Feature permission not seeded in ARC.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Touches only this one permission — other group permissions are untouched.
        if enabled:
            group.permissions.add(perm)
        else:
            group.permissions.remove(perm)

        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=(
                f"Affiliate feature '{codename}' "
                f"{'granted to' if enabled else 'revoked from'} group '{group.name}'"
            ),
            request=request,
        )

        return Response({
            'id': group.id,
            'name': group.name,
            'features': _group_feature_codes(group),
        })


def _clean_group_name(raw):
    """Return (name, error). Enforces non-empty + not-a-staff-name."""
    name = (raw or '').strip()
    if not name:
        return None, 'Group name is required.'
    if len(name) > 150:
        return None, 'Group name is too long (max 150 characters).'
    if _is_staff_group(name):
        return None, 'That name is reserved for internal staff groups.'
    return name, None


class AffiliateAccessGroupsView(APIView):
    """POST to create a new affiliate group (starts with no features)."""

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'

    def post(self, request):
        name, err = _clean_group_name(request.data.get('name'))
        if err:
            return Response({'error': err}, status=status.HTTP_400_BAD_REQUEST)
        if Group.objects.filter(name=name).exists():
            return Response({'error': 'A group with this name already exists.'},
                            status=status.HTTP_400_BAD_REQUEST)

        group = Group.objects.create(name=name)
        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f"Created affiliate group '{group.name}'",
            request=request,
        )
        return Response(
            {'id': group.id, 'name': group.name, 'features': []},
            status=status.HTTP_201_CREATED,
        )


class AffiliateAccessGroupDetailView(APIView):
    """PATCH to rename, DELETE to remove an affiliate group."""

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'

    def _get_affiliate_group(self, group_id):
        """Return (group, error_response)."""
        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            return None, Response({'error': 'Group not found.'},
                                  status=status.HTTP_404_NOT_FOUND)
        if _is_staff_group(group.name):
            return None, Response(
                {'error': 'Internal staff groups are managed separately.'},
                status=status.HTTP_400_BAD_REQUEST)
        return group, None

    def patch(self, request, group_id):
        group, err_resp = self._get_affiliate_group(group_id)
        if err_resp:
            return err_resp

        name, err = _clean_group_name(request.data.get('name'))
        if err:
            return Response({'error': err}, status=status.HTTP_400_BAD_REQUEST)
        if Group.objects.filter(name=name).exclude(id=group.id).exists():
            return Response({'error': 'A group with this name already exists.'},
                            status=status.HTTP_400_BAD_REQUEST)

        old_name = group.name
        group.name = name
        group.save(update_fields=['name'])
        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f"Renamed affiliate group '{old_name}' to '{name}'",
            request=request,
        )
        return Response({
            'id': group.id,
            'name': group.name,
            'features': _group_feature_codes(group),
        })

    def delete(self, request, group_id):
        group, err_resp = self._get_affiliate_group(group_id)
        if err_resp:
            return err_resp

        name = group.name
        # Deleting cascades auth_user_groups / auth_group_permissions (removes
        # membership + feature grants); users themselves are never deleted.
        group.delete()
        write_audit_log(
            user=request.user,
            action=AccessAuditLog.ACTION_SENSITIVE_CHANGE,
            detail=f"Deleted affiliate group '{name}'",
            request=request,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
