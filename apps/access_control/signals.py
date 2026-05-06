"""
Signals keeping the permission cache fresh and auditing superuser changes.

Within this process, a role/permission/assignment write bumps the cache version
immediately. Cross-process invalidation (e.g. an admin editing roles in ARC's
/admin/) is bounded by CACHE_PERMISSIONS_TTL — see services.py.
"""

from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from apps.access_control.audit import log_superuser_change
from apps.access_control.models import AccessRolePermission, UserAccessRole
from apps.access_control.services import (
    bump_permission_cache_version,
    invalidate_user_permissions,
)


@receiver(post_save, sender=UserAccessRole)
def on_user_role_saved(sender, instance, created, **kwargs):
    invalidate_user_permissions(instance.user)
    bump_permission_cache_version()


@receiver(post_delete, sender=UserAccessRole)
def on_user_role_deleted(sender, instance, **kwargs):
    invalidate_user_permissions(instance.user)
    bump_permission_cache_version()


@receiver(post_save, sender=AccessRolePermission)
@receiver(post_delete, sender=AccessRolePermission)
def on_role_permission_row_changed(sender, instance, **kwargs):
    bump_permission_cache_version()


def _connect_user_superuser_audit():
    from django.contrib.auth import get_user_model

    User = get_user_model()

    @receiver(pre_save, sender=User)
    def audit_superuser_change(sender, instance, **kwargs):
        if not instance.pk:
            return
        try:
            previous = User.objects.get(pk=instance.pk)
        except User.DoesNotExist:
            return
        if previous.is_superuser != instance.is_superuser:
            instance._arc_superuser_changed = (
                previous.is_superuser,
                instance.is_superuser,
            )

    @receiver(post_save, sender=User)
    def log_superuser_if_changed(sender, instance, **kwargs):
        change = getattr(instance, '_arc_superuser_changed', None)
        if change is not None:
            request = getattr(instance, '_arc_request', None)
            actor = getattr(request, 'user', None) if request else None
            if actor and actor.is_authenticated:
                log_superuser_change(request, instance, instance.is_superuser)


_connect_user_superuser_audit()
