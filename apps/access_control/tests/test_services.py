"""
Sanity tests for the ported permission-resolution service.

Run with the test settings shim:
    python manage.py test apps.access_control --settings=config.settings.test
"""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings

from apps.access_control import permissions as P
from apps.access_control import services
from apps.access_control.models import (
    AccessRole,
    AccessRolePermission,
    FeaturePermission,
    UserAccessRole,
)

from ._schema import create_access_control_schema

User = get_user_model()


class AccessControlServiceTestCase(TestCase):
    """Base case that materialises the unmanaged RBAC tables in the test DB."""

    @classmethod
    def setUpClass(cls):
        # Build the unmanaged tables BEFORE super() opens the class-level atomic:
        # SQLite's schema editor must toggle FK-check pragmas outside a
        # transaction, which it can't do once TestCase has entered atomic().
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        cache.clear()

    # -- helpers ----------------------------------------------------------
    def _perm(self, codename, **kw):
        return FeaturePermission.objects.create(
            codename=codename, name=codename, **kw
        )

    def _role(self, slug, codenames, **kw):
        role = AccessRole.objects.create(slug=slug, name=slug, **kw)
        for code in codenames:
            AccessRolePermission.objects.create(
                role=role, permission=FeaturePermission.objects.get(codename=code)
            )
        return role

    def _user(self, username, **kw):
        return User.objects.create_user(username=username, password='x', **kw)


class PermissionResolutionTests(AccessControlServiceTestCase):
    def setUp(self):
        super().setUp()
        self._perm(P.ADMIN_VIEW_PORTAL)
        self._perm('clients.view')
        self._perm('clients.change')
        self._perm(P.ACCESS_VIEW_ONLY)

    def test_roles_are_authoritative(self):
        user = self._user('agent', is_staff=True)
        role = self._role('viewer', [P.ADMIN_VIEW_PORTAL, 'clients.view'])
        UserAccessRole.objects.create(user=user, role=role)

        perms = services.get_user_permission_codenames(user)
        self.assertEqual(perms, frozenset({P.ADMIN_VIEW_PORTAL, 'clients.view'}))

    def test_role_without_view_portal_yields_no_access(self):
        user = self._user('agent', is_staff=True)
        role = self._role('orphan', ['clients.view'])  # no admin.view_portal
        UserAccessRole.objects.create(user=user, role=role)

        self.assertEqual(services.get_user_permission_codenames(user), frozenset())

    @override_settings(ARC_ACCESS_CONTROL={'LEGACY_STAFF_FULL_ACCESS': True})
    def test_legacy_staff_without_roles_gets_full_access(self):
        user = self._user('legacy', is_staff=True)
        perms = services.get_user_permission_codenames(user)
        self.assertIn('clients.change', perms)

    @override_settings(ARC_ACCESS_CONTROL={'LEGACY_STAFF_FULL_ACCESS': False})
    def test_legacy_disabled_staff_without_roles_gets_nothing(self):
        user = self._user('legacy', is_staff=True)
        self.assertEqual(services.get_user_permission_codenames(user), frozenset())

    def test_superuser_gets_all_active_codenames(self):
        su = self._user('root', is_staff=True, is_superuser=True)
        perms = services.get_user_permission_codenames(su)
        self.assertIn('clients.change', perms)
        self.assertIn(P.ACCESS_VIEW_ONLY, perms)

    def test_view_only_flag(self):
        user = self._user('ro', is_staff=True)
        role = self._role('ro', [P.ADMIN_VIEW_PORTAL, P.ACCESS_VIEW_ONLY, 'clients.view'])
        UserAccessRole.objects.create(user=user, role=role)
        self.assertTrue(services.user_is_view_only(user))


class CanAssignRoleSubsetTests(AccessControlServiceTestCase):
    """The privilege-escalation invariant: assignable role perms ⊆ assigner perms."""

    def setUp(self):
        super().setUp()
        for c in [P.ADMIN_VIEW_PORTAL, P.ADMIN_MANAGE_ROLES, 'clients.view',
                  'clients.change', 'policies.change']:
            self._perm(c)

    def test_cannot_assign_role_exceeding_own_permissions(self):
        manager = self._user('manager', is_staff=True)
        manager_role = self._role(
            'manager', [P.ADMIN_VIEW_PORTAL, P.ADMIN_MANAGE_ROLES, 'clients.view']
        )
        UserAccessRole.objects.create(user=manager, role=manager_role)

        # Role granting policies.change, which the manager does NOT hold.
        elevated = self._role('elevated', [P.ADMIN_VIEW_PORTAL, 'policies.change'])

        self.assertFalse(services.can_assign_role(manager, elevated))

    def test_can_assign_role_within_own_permissions(self):
        manager = self._user('manager', is_staff=True)
        manager_role = self._role(
            'manager', [P.ADMIN_VIEW_PORTAL, P.ADMIN_MANAGE_ROLES,
                        'clients.view', 'clients.change']
        )
        UserAccessRole.objects.create(user=manager, role=manager_role)

        subset = self._role('subset', [P.ADMIN_VIEW_PORTAL, 'clients.view'])
        self.assertTrue(services.can_assign_role(manager, subset))

    def test_superuser_can_assign_anything(self):
        su = self._user('root', is_staff=True, is_superuser=True)
        elevated = self._role('elevated', [P.ADMIN_VIEW_PORTAL, 'policies.change'])
        self.assertTrue(services.can_assign_role(su, elevated))

    def test_assignable_roles_filters_to_subset(self):
        manager = self._user('manager', is_staff=True)
        manager_role = self._role(
            'manager', [P.ADMIN_VIEW_PORTAL, P.ADMIN_MANAGE_ROLES, 'clients.view']
        )
        UserAccessRole.objects.create(user=manager, role=manager_role)

        ok = self._role('ok', [P.ADMIN_VIEW_PORTAL, 'clients.view'])
        too_much = self._role('too_much', [P.ADMIN_VIEW_PORTAL, 'policies.change'])

        assignable = set(services.assignable_roles(manager).values_list('slug', flat=True))
        self.assertIn('ok', assignable)
        self.assertIn('manager', assignable)
        self.assertNotIn('too_much', assignable)
