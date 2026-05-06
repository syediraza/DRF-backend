"""
Admin RBAC models — UNMANAGED mirror of ARC's ``access_control`` app.

arc-backend shares ARC's database. ARC owns these tables and their migrations
(see ``arc/access_control/migrations/0001_initial.py``); arc-backend only needs
ORM access to the existing rows. Every model therefore declares
``managed = False`` and an explicit ``db_table`` matching the identifier ARC
created (Django's default ``<app_label>_<model>`` naming under app_label
``access_control``).

``managed = False`` disables *schema* management only. These models still read
AND write rows at runtime: creating roles, attaching permissions, assigning
roles to users, and writing audit entries are all live writes. Only
``FeaturePermission`` is read-only by convention — ARC seeds and owns it.

The app label ``access_control`` is also listed in
``settings.FIRST_PARTY_APP_LABELS`` so ``MIGRATION_MODULES`` and the schema
safety router guarantee ``migrate``/``makemigrations`` never touch these tables.

Governs admin-staff access to THIS admin portal. Unrelated to the affiliate
``core.Role`` and Django ``auth.Group``s used by the affiliate-facing dashboard.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class FeaturePermission(models.Model):
    """Configurable feature permission (read-only here — ARC seeds these)."""

    codename = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    is_sensitive = models.BooleanField(
        default=False,
        help_text='Sensitive permissions are audited when granted or used.',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'access_control_featurepermission'
        ordering = ['category', 'name']
        verbose_name = 'feature permission'
        verbose_name_plural = 'feature permissions'

    def __str__(self):
        return f'{self.name} ({self.codename})'


class AccessRole(models.Model):
    """Named role aggregating feature permissions (supports many per user)."""

    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(
        FeaturePermission,
        through='AccessRolePermission',
        related_name='roles',
        blank=True,
    )
    is_system = models.BooleanField(
        default=False,
        help_text='System roles cannot be deleted via admin.',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'access_control_accessrole'
        ordering = ['name']
        verbose_name = 'access role'
        verbose_name_plural = 'access roles'

    def __str__(self):
        return self.name


class AccessRolePermission(models.Model):
    """Maps a permission to a role (the role↔permission join table)."""

    role = models.ForeignKey(AccessRole, on_delete=models.CASCADE)
    permission = models.ForeignKey(FeaturePermission, on_delete=models.CASCADE)
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'access_control_accessrolepermission'
        unique_together = [('role', 'permission')]
        verbose_name = 'role permission'
        verbose_name_plural = 'role permissions'

    def __str__(self):
        return f'{self.role} → {self.permission.codename}'


class UserAccessRole(models.Model):
    """Assigns one or more access roles to a user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='access_roles',
    )
    role = models.ForeignKey(
        AccessRole,
        on_delete=models.CASCADE,
        related_name='user_assignments',
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='access_role_assignments_made',
    )

    class Meta:
        managed = False
        db_table = 'access_control_useraccessrole'
        unique_together = [('user', 'role')]
        verbose_name = 'user access role'
        verbose_name_plural = 'user access roles'

    def __str__(self):
        return f'{self.user} — {self.role}'

    def clean(self):
        super().clean()
        if not self.role.is_active:
            raise ValidationError({'role': 'Cannot assign an inactive role.'})


class AccessAuditLog(models.Model):
    """Audit trail for permission-sensitive admin actions."""

    ACTION_GRANT_ROLE = 'grant_role'
    ACTION_REVOKE_ROLE = 'revoke_role'
    ACTION_PERMISSION_DENIED = 'permission_denied'
    ACTION_SENSITIVE_CHANGE = 'sensitive_change'
    ACTION_SUPERUSER_CHANGE = 'superuser_change'
    ACTION_INVITE_SENT = 'invite_sent'
    ACTION_REQUEST_APPROVED = 'request_approved'
    ACTION_REQUEST_REJECTED = 'request_rejected'
    ACTION_IMPERSONATE_START = 'impersonate_start'
    ACTION_IMPERSONATE_STOP = 'impersonate_stop'

    ACTION_CHOICES = [
        (ACTION_GRANT_ROLE, 'Role granted'),
        (ACTION_REVOKE_ROLE, 'Role revoked'),
        (ACTION_PERMISSION_DENIED, 'Permission denied'),
        (ACTION_SENSITIVE_CHANGE, 'Sensitive change'),
        (ACTION_SUPERUSER_CHANGE, 'Superuser flag changed'),
        (ACTION_INVITE_SENT, 'Invite sent'),
        (ACTION_REQUEST_APPROVED, 'User request approved'),
        (ACTION_REQUEST_REJECTED, 'User request rejected'),
        (ACTION_IMPERSONATE_START, 'Impersonation started'),
        (ACTION_IMPERSONATE_STOP, 'Impersonation stopped'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='access_audit_logs',
    )
    action = models.CharField(max_length=32, choices=ACTION_CHOICES)
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='access_audit_targets',
    )
    detail = models.TextField(blank=True)
    path = models.CharField(max_length=512, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'access_control_accessauditlog'
        ordering = ['-created_at']
        verbose_name = 'access audit log'
        verbose_name_plural = 'access audit logs'

    def __str__(self):
        return f'{self.action} by {self.user_id} at {self.created_at}'


class ImpersonationSession(models.Model):
    """UNMANAGED mirror of ARC's ``access_control_impersonationsession``.

    Anchors a portal JWT impersonation session: ``jti`` ties it to the issued
    refresh token so it can be force-revoked, and ``is_active``/``ended_at``
    track the lifecycle. ARC owns the schema; this is a live read/write mirror.
    """

    impersonator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='impersonation_sessions_started',
    )
    target = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='impersonation_sessions_received',
    )
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    jti = models.CharField(max_length=255, blank=True, db_index=True)
    is_active = models.BooleanField(default=True)
    reason = models.TextField(blank=True)

    class Meta:
        managed = False
        db_table = 'access_control_impersonationsession'
        ordering = ['-started_at']
        verbose_name = 'impersonation session'
        verbose_name_plural = 'impersonation sessions'

    def __str__(self):
        return f'{self.impersonator_id} as {self.target_id} (active={self.is_active})'
