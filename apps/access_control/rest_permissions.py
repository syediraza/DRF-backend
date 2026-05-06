"""
DRF permission enforcement for admin RBAC.

``HasFeaturePermission`` replaces the nine duplicated ``IsGlobalAdmin*User``
group-name classes. It is the server-side "don't trust the frontend" layer:
every admin endpoint is gated on the requesting user's *effective* feature
permissions (resolved in services.py), never on anything the client sends.

How a view declares its requirement (checked in this order):
  1. ``access_permissions = {'<action>': '<codename>', ...}`` — explicit per
     DRF-action (or per custom @action) override.
  2. ``access_permission = '<codename>'`` — one codename for every action
     (feature/admin endpoints, e.g. 'admin.manage_users').
  3. ``access_resource = ('<app_label>', '<model>')`` — per-model CRUD; the DRF
     action is mapped to view/add/change/delete and combined into
     '<app_label>.<model>.<action>' (matching ARC's seeded codenames).

Enforcement rules (mirroring arc.services.can_perform_admin_action):
  * superuser bypasses everything;
  * baseline gate: the user must satisfy admin.view_portal (chosen project-wide
    gate) or the request is denied and audited;
  * a view with no declared requirement is denied (fail closed).

Permissions are additive (a pure UNION of every assigned role's codenames):
  * an action is allowed iff the user holds the required codename;
  * ``access.view_only`` is an informational marker ONLY — it does NOT block
    mutations. A user is effectively read-only simply by not holding any
    mutation codename; if another assigned role grants ``*.add/.change/.delete``,
    that grant takes effect (the view-only role never subtracts it).
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.access_control import services
from apps.access_control.audit import log_permission_denied

# DRF viewset action -> Django model action verb.
_DRF_ACTION_TO_DB = {
    'list': 'view',
    'retrieve': 'view',
    'create': 'add',
    'update': 'change',
    'partial_update': 'change',
    'destroy': 'delete',
}


class HasFeaturePermission(BasePermission):
    message = 'You do not have permission to perform this action.'

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if services.is_true_superuser(user):
            return True

        # Baseline portal gate (admin.view_portal, or legacy-staff bridge).
        if not services.user_can_access_admin_portal(user):
            log_permission_denied(request, detail='Blocked: missing admin.view_portal')
            return False

        required = self._resolve_codename(view, request)
        if not required:
            # Misconfigured view (no requirement declared) — fail closed.
            return False

        # Pure UNION model: authorization is decided solely by whether the user
        # holds the required codename. access.view_only is NOT enforced here — a
        # user without mutation codenames is naturally read-only, and a mutation
        # codename granted by any other assigned role must still take effect.
        # ``required`` may be a single codename (must hold it) or a tuple/list
        # of codenames (must hold ANY — mirrors arc's multi-permission views).
        if isinstance(required, (list, tuple)):
            ok = services.user_has_any_permission(user, required)
        else:
            ok = services.user_has_permission(user, required)
        if not ok:
            log_permission_denied(request, detail=f'Missing permission: {required}')
            return False

        return True

    def has_object_permission(self, request, view, obj):
        # Action-level checks already cover detail routes; nothing object-specific.
        return True

    def _resolve_codename(self, view, request):
        action = getattr(view, 'action', None)

        per_action = getattr(view, 'access_permissions', None)
        if per_action and action in per_action:
            return per_action[action]

        single = getattr(view, 'access_permission', None)
        if single:
            return single

        resource = getattr(view, 'access_resource', None)
        if resource is None:
            resource = self._auto_resource(view)
        if resource:
            app_label, model = resource
            db_action = _DRF_ACTION_TO_DB.get(action)
            if db_action is None:
                # Custom @action without an explicit mapping: safe methods read,
                # everything else is treated as a change.
                db_action = 'view' if request.method in SAFE_METHODS else 'change'
            return f'{app_label}.{model}.{db_action}'

        return None

    @staticmethod
    def _auto_resource(view):
        """
        Derive (app_label, model_name) from the view's own model so standard
        ModelViewSets need no explicit declaration. Falls back to None for
        APIViews / views without a model — those must declare access_permission.

        Auto-derivation fails CLOSED: if the derived codename was never seeded,
        no role grants it, so only superusers (and legacy-staff during rollout)
        pass — an over-restriction caught in testing, never an open door.
        """
        model = None
        qs = getattr(view, 'queryset', None)
        if qs is not None:
            model = qs.model
        elif hasattr(view, 'get_queryset'):
            try:
                model = view.get_queryset().model
            except Exception:
                model = None
        if model is None:
            return None
        return (model._meta.app_label, model._meta.model_name)
