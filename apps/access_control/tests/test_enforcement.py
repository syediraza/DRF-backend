"""
Tests for the DRF HasFeaturePermission enforcement class.

Run with: python manage.py test apps.access_control --settings=config.settings.test
"""

from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from apps.access_control.models import (
    AccessRole,
    AccessRolePermission,
    FeaturePermission,
    UserAccessRole,
)
from apps.access_control.rest_permissions import HasFeaturePermission

from ._schema import create_access_control_schema

User = get_user_model()
VIEW_PORTAL = 'admin.view_portal'
# Auto-derived codename for a view whose model is AccessRole.
ROLE_VIEW = 'access_control.accessrole.view'
ROLE_CHANGE = 'access_control.accessrole.change'
MANAGE_USERS = 'admin.manage_users'
VIEW_ONLY = 'access.view_only'


class EnforcementTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        cache.clear()
        self.factory = APIRequestFactory()
        for code in [VIEW_PORTAL, ROLE_VIEW, ROLE_CHANGE, MANAGE_USERS, VIEW_ONLY]:
            FeaturePermission.objects.get_or_create(codename=code, defaults={'name': code})

    def _user_with(self, *codenames, is_staff=False, is_superuser=False):
        u = User.objects.create_user(
            username=f'u{User.objects.count()}', password='x',
            is_staff=is_staff, is_superuser=is_superuser,
        )
        if codenames:
            role = AccessRole.objects.create(slug=f's{AccessRole.objects.count()}', name='r')
            for c in codenames:
                AccessRolePermission.objects.create(
                    role=role, permission=FeaturePermission.objects.get(codename=c)
                )
            UserAccessRole.objects.create(user=u, role=role)
        return u

    def _check(self, user, *, method='get', action='list', model=AccessRole,
               access_permission=None):
        request = getattr(self.factory, method)('/x/')
        request.user = user
        view = SimpleNamespace(action=action)
        if access_permission:
            view.access_permission = access_permission
        else:
            view.queryset = model.objects.all()
        return HasFeaturePermission().has_permission(request, view)

    # -- auto-derive ------------------------------------------------------
    def test_autoderive_allows_with_resource_perm(self):
        user = self._user_with(VIEW_PORTAL, ROLE_VIEW)
        self.assertTrue(self._check(user, action='list'))

    def test_autoderive_denies_without_resource_perm(self):
        user = self._user_with(VIEW_PORTAL)  # has portal but not accessrole.view
        self.assertFalse(self._check(user, action='list'))

    # -- baseline portal gate --------------------------------------------
    def test_denied_without_view_portal(self):
        # Role omits view_portal -> resolution returns nothing -> portal denied.
        user = self._user_with(ROLE_VIEW)
        self.assertFalse(self._check(user, action='list'))

    # -- view-only is informational, NOT a block (pure UNION) ------------
    def test_view_only_does_not_block_when_mutation_granted(self):
        # Holds access.view_only AND the change codename (as if from a second
        # role). The mutation must be ALLOWED — view_only never overrides a grant.
        user = self._user_with(VIEW_PORTAL, VIEW_ONLY, ROLE_VIEW, ROLE_CHANGE)
        self.assertTrue(self._check(user, method='get', action='list'))
        self.assertTrue(self._check(user, method='patch', action='partial_update'))

    def test_view_only_only_user_cannot_mutate(self):
        # A view-only role grants no mutation codename, so the user is read-only
        # by ABSENCE of the codename (not by a special view_only block).
        user = self._user_with(VIEW_PORTAL, VIEW_ONLY, ROLE_VIEW)
        self.assertTrue(self._check(user, method='get', action='list'))
        self.assertFalse(self._check(user, method='patch', action='partial_update'))

    # -- explicit access_permission --------------------------------------
    def test_explicit_permission_required(self):
        ok = self._user_with(VIEW_PORTAL, MANAGE_USERS)
        no = self._user_with(VIEW_PORTAL)
        self.assertTrue(self._check(ok, action='list', access_permission=MANAGE_USERS))
        self.assertFalse(self._check(no, action='list', access_permission=MANAGE_USERS))

    # -- superuser & anonymous -------------------------------------------
    def test_superuser_bypasses(self):
        su = self._user_with(is_staff=True, is_superuser=True)
        self.assertTrue(self._check(su, method='post', action='create'))

    def test_anonymous_denied(self):
        from django.contrib.auth.models import AnonymousUser
        self.assertFalse(self._check(AnonymousUser(), action='list'))

    # -- legacy staff bridge ---------------------------------------------
    def test_legacy_staff_without_roles_allowed(self):
        staff = self._user_with(is_staff=True)  # no roles -> bridge grants all
        self.assertTrue(self._check(staff, action='list'))
