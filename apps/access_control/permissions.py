"""
Codename references for admin RBAC.

These constants mirror the permission codenames ARC defines and seeds into the
shared ``access_control_featurepermission`` table (see
``arc/access_control/permissions.py``). arc-backend does NOT seed or own these
rows — it only references the codename strings when resolving and enforcing
permissions, so the strings here MUST match ARC's exactly.

The per-resource × action codenames that arc-backend's API enforces are mapped
to viewsets in Phase 3 against whatever ARC has actually seeded; this module
holds only the portal/feature-level constants the resolution logic needs.
"""

# Portal & administration
ADMIN_VIEW_PORTAL = 'admin.view_portal'
ADMIN_MANAGE_USERS = 'admin.manage_users'
ADMIN_MANAGE_ROLES = 'admin.manage_roles'
ADMIN_MANAGE_PERMISSIONS = 'admin.manage_permissions'
ADMIN_SYSTEM_SETTINGS = 'admin.system_settings'
ADMIN_ACCESS_CONTROL = 'admin.access_control'
ADMIN_IMPERSONATE_USERS = 'admin.impersonate_users'

# Policies (Epic sync admin actions)
POLICIES_SYNC = 'policies.sync'

# Informational marker for "view-only" roles. NOT an enforcement flag: it does
# not block or subtract mutations. Permissions are a pure UNION of all assigned
# roles, so a user is read-only only when no role grants a mutation codename.
#
# ADMIN WARNING: If a user is assigned only a View Only role, they have
# read-only access (they hold no create/update/delete permissions). If
# additional roles grant create/update/delete, those combine with the View Only
# role — access.view_only does not subtract or block them.
ACCESS_VIEW_ONLY = 'access.view_only'
