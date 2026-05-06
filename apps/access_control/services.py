"""
Permission resolution and caching for admin RBAC (ported from ARC).

Cross-process cache note: arc-backend and ARC are separate processes. The
cache key namespace here is identical to ARC's (``arc_access_perms:``) so that
IF both are ever pointed at one shared cache backend, a version bump in either
invalidates both. Today neither shares a backend (both default to per-process
LocMemCache), so the authoritative cross-process/cross-worker staleness bound is
``CACHE_PERMISSIONS_TTL`` (set low — 60s — in settings). The version bump still
gives instant invalidation for writes made within this process.

ARC-admin-specific helpers (admin-site model_permissions / can_perform_admin_action)
are intentionally NOT ported; DRF endpoint enforcement is mapped separately in
Phase 3.
"""

from __future__ import annotations

from typing import FrozenSet, Iterable

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache

from apps.access_control import permissions as P

User = get_user_model()

CACHE_KEY_PREFIX = 'arc_access_perms:'
CACHE_VERSION_KEY = 'arc_access_perms:version'


def _config() -> dict:
    """Retrieve access control configuration dictionary from settings."""
    return getattr(settings, 'ARC_ACCESS_CONTROL', {})



def _cache_ttl() -> int:
    """Retrieve permission cache time-to-live (in seconds) from configuration."""
    return int(_config().get('CACHE_PERMISSIONS_TTL', 60))



def bump_permission_cache_version() -> None:
    """Invalidate all cached user permission sets (this backend only)."""
    try:
        cache.incr(CACHE_VERSION_KEY)
    except ValueError:
        cache.set(CACHE_VERSION_KEY, 1, timeout=None)


def _cache_key(user_id: int) -> str:
    version = cache.get(CACHE_VERSION_KEY, 0)
    return f'{CACHE_KEY_PREFIX}{version}:{user_id}'


def legacy_staff_full_access() -> bool:
    """
    When True, is_staff users with no assigned access roles retain full admin
    access (migration compatibility). Set False once roles are assigned.
    """
    return bool(_config().get('LEGACY_STAFF_FULL_ACCESS', True))


def is_true_superuser(user) -> bool:
    """Django superuser — unrestricted bypass (limit to break-glass accounts)."""
    return bool(user and user.is_authenticated and user.is_superuser)


def user_has_assigned_roles(user) -> bool:
    """
    Check if the user has any active access roles assigned.

    Args:
        user: The user instance to check.

    Returns:
        bool: True if user is authenticated and has at least one active role.
    """
    if not user or not user.is_authenticated:
        return False
    from apps.access_control.models import UserAccessRole

    return UserAccessRole.objects.filter(
        user=user,
        role__is_active=True,
    ).exists()


def get_user_permission_codenames(user) -> FrozenSet[str]:
    """
    Effective feature permissions for a user.

    Superusers receive all active codenames. Staff without roles may receive
    full access when LEGACY_STAFF_FULL_ACCESS is enabled.
    """
    if not user or not user.is_authenticated:
        return frozenset()

    if is_true_superuser(user):
        return _all_active_codenames()

    cached = cache.get(_cache_key(user.pk))
    if cached is not None:
        return frozenset(cached)

    codenames = _resolve_user_permissions(user)
    cache.set(_cache_key(user.pk), list(codenames), timeout=_cache_ttl())
    return codenames


def _resolve_user_permissions(user) -> FrozenSet[str]:
    """Effective codenames for a user, as a pure UNION of their roles.

    Permission model (additive):
      1. Multiple roles are combined using UNION.
      2. Permissions from ALL of the user's active roles are merged into one set.
      3. A view-only role does NOT remove or block permissions granted by another
         role — access.view_only is only an informational marker.
      4. Mutation access therefore depends solely on holding the explicit
         mutation codename (``<app>.<model>.{add,change,delete}``); a user is
         read-only precisely when no assigned role grants such a codename.

    (The one non-additive rule is the baseline admin.view_portal gate below,
    which is an all-or-nothing portal-access requirement, not a per-permission
    subtraction.)
    """
    from apps.access_control.models import FeaturePermission, UserAccessRole

    role_ids = UserAccessRole.objects.filter(
        user=user,
        role__is_active=True,
    ).values_list('role_id', flat=True)

    if not role_ids:
        # Legacy full access applies only to staff with NO assigned roles.
        if user.is_staff and legacy_staff_full_access():
            return _all_active_codenames()
        return frozenset()

    codenames = set(
        FeaturePermission.objects.filter(
            is_active=True,
            roles__id__in=role_ids,
        ).values_list('codename', flat=True).distinct()
    )

    # Once a user has roles, those roles are authoritative — we never escalate
    # back to full access. A user whose roles omit admin.view_portal simply has
    # no portal access (this is how access is intentionally limited/removed).
    if P.ADMIN_VIEW_PORTAL not in codenames:
        return frozenset()

    return frozenset(codenames)


def _all_active_codenames() -> FrozenSet[str]:
    from apps.access_control.models import FeaturePermission

    return frozenset(
        FeaturePermission.objects.filter(is_active=True).values_list(
            'codename', flat=True
        )
    )


def user_has_permission(user, codename: str) -> bool:
    """
    Verify if the user has a specific permission codename.

    Args:
        user: The user instance to evaluate.
        codename (str): The unique permission codename.

    Returns:
        bool: True if user is a superuser or holds the requested codename.
    """
    if is_true_superuser(user):
        return True
    return codename in get_user_permission_codenames(user)


def user_has_any_permission(user, codenames: Iterable[str]) -> bool:
    """
    Verify if the user holds at least one permission from a set of codenames.

    Args:
        user: The user instance to evaluate.
        codenames (Iterable[str]): An iterable collection of codename strings.

    Returns:
        bool: True if user is a superuser or holds any of the requested permissions.
    """
    if is_true_superuser(user):
        return True
    perms = get_user_permission_codenames(user)
    return any(c in perms for c in codenames)


def user_can_access_admin_portal(user) -> bool:
    # NOTE: arc additionally requires is_staff because its portal is Django
    # /admin/. arc-backend is a JWT API whose chosen baseline gate is the
    # admin.view_portal codename, so is_staff is NOT hard-required here — a
    # non-staff user who holds view_portal via a role may use the API. Legacy
    # is_staff users still pass via the LEGACY_STAFF_FULL_ACCESS bridge, which
    # grants them view_portal implicitly in get_user_permission_codenames().
    if is_true_superuser(user):
        return True
    if not user or not user.is_authenticated or not user.is_active:
        return False
    return user_has_permission(user, P.ADMIN_VIEW_PORTAL)


def user_is_view_only(user) -> bool:
    """Whether the user holds the informational access.view_only marker.

    INFORMATIONAL ONLY — this is NOT used for enforcement. Permissions are a pure
    UNION, so access.view_only never blocks a mutation the user is granted by
    another role. Use it only for display hints (e.g. a "view-only" badge). To
    decide if a user may mutate, check the specific mutation codename instead.
    """
    if is_true_superuser(user):
        return False
    perms = get_user_permission_codenames(user)
    return P.ACCESS_VIEW_ONLY in perms


def role_permission_codenames(role) -> FrozenSet[str]:
    """
    Retrieve all active permission codenames granted by a specific role.

    Args:
        role: The AccessRole instance.

    Returns:
        FrozenSet[str]: A frozen set of active permission codenames.
    """
    return frozenset(
        role.permissions.filter(is_active=True).values_list('codename', flat=True)
    )


def can_assign_role(user, role) -> bool:
    """
    Determine if a user has sufficient authorization to assign a role to others.

    Implements the grantor-capability rule: a non-superuser can only delegate roles
    whose permissions are a subset of their own permissions.

    Args:
        user: The user attempting to delegate/assign.
        role: The AccessRole instance to assign.

    Returns:
        bool: True if the user is authorized to assign the role.
    """
    if is_true_superuser(user):
        return True
    if not user or not user.is_authenticated:
        return False
    user_perms = get_user_permission_codenames(user)
    return role_permission_codenames(role) <= user_perms


def assignable_roles(user):
    """
    Retrieve a queryset of active AccessRoles that the user is authorized to assign.

    Args:
        user: The user instance whose delegatable roles are queried.

    Returns:
        QuerySet: A filtered queryset of AccessRole objects.
    """
    from apps.access_control.models import AccessRole

    qs = AccessRole.objects.filter(is_active=True)
    if is_true_superuser(user):
        return qs
    user_perms = get_user_permission_codenames(user)
    allowed_ids = [
        role.pk
        for role in qs.prefetch_related('permissions')
        if role_permission_codenames(role) <= user_perms
    ]
    return qs.filter(pk__in=allowed_ids)


def invalidate_user_permissions(user) -> None:
    if user and user.pk:
        cache.delete(_cache_key(user.pk))
