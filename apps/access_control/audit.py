"""Audit logging for permission-sensitive admin operations (ported from ARC).

Writes rows into the shared ``access_control_accessauditlog`` table — a runtime
write that works under ``managed = False``. Distinct from arc-backend's existing
HTTP-request ``UserActionLog``: this captures RBAC change events specifically.
"""

from __future__ import annotations

import logging
from typing import Optional

from django.conf import settings

logger = logging.getLogger('access_control.audit')


def _enabled() -> bool:
    cfg = getattr(settings, 'ARC_ACCESS_CONTROL', {})
    return bool(cfg.get('LOG_SENSITIVE_ACTIONS', True))


def _client_ip(request) -> Optional[str]:
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def write_audit_log(
    *,
    user,
    action: str,
    detail: str = '',
    target_user=None,
    path: str = '',
    request=None,
) -> None:
    if not _enabled():
        return

    from apps.access_control.models import AccessAuditLog

    # Dual-identity: if this action happens during impersonation, record the real
    # admin (request.impersonator) alongside the acting (impersonated) user.
    impersonator = getattr(request, 'impersonator', None) if request else None
    if impersonator is not None:
        detail = (
            f'{detail} [impersonated by {impersonator.username} '
            f'(id={impersonator.id})]'
        ).strip()

    ip = _client_ip(request) if request else None
    AccessAuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        target_user=target_user,
        detail=detail,
        path=path or (request.path if request else ''),
        ip_address=ip,
    )
    logger.info(
        'access_audit action=%s user=%s path=%s detail=%s',
        action,
        getattr(user, 'username', None),
        path,
        detail,
    )


def log_permission_denied(request, detail: str = '') -> None:
    from apps.access_control.models import AccessAuditLog

    write_audit_log(
        user=request.user,
        action=AccessAuditLog.ACTION_PERMISSION_DENIED,
        detail=detail,
        path=request.path,
        request=request,
    )


def log_role_change(request, target_user, role_name: str, granted: bool) -> None:
    from apps.access_control.models import AccessAuditLog

    action = (
        AccessAuditLog.ACTION_GRANT_ROLE
        if granted
        else AccessAuditLog.ACTION_REVOKE_ROLE
    )
    write_audit_log(
        user=request.user if request else None,
        action=action,
        target_user=target_user,
        detail=f'Role: {role_name}',
        path=request.path if request else '',
        request=request,
    )


def log_superuser_change(request, target_user, new_value: bool) -> None:
    from apps.access_control.models import AccessAuditLog

    write_audit_log(
        user=request.user if request else None,
        action=AccessAuditLog.ACTION_SUPERUSER_CHANGE,
        target_user=target_user,
        detail=f'is_superuser={new_value}',
        path=request.path if request else '',
        request=request,
    )
