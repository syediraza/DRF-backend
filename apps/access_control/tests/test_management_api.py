"""
Phase 4 RBAC management API tests: subset guards, is_system protection,
MeView resolver parity, and the pinned portal-denial for non-staff users.

Run: python manage.py test apps.access_control --settings=config.settings.test
"""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.access_control import services
from apps.access_control.models import (
    AccessRole,
    AccessRolePermission,
    FeaturePermission,
    UserAccessRole,
)

from ._schema import create_access_control_schema

User = get_user_model()

VIEW_PORTAL = 'admin.view_portal'
MANAGE_ROLES = 'admin.manage_roles'
MANAGE_PERMS = 'admin.manage_permissions'
ACCESS_CONTROL = 'admin.access_control'
CLIENTS_VIEW = 'client.client.view'
POLICIES_CHANGE = 'policy.policy.change'

BASE = '/api/v1/access-control'


class ManagementApiTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        for c in [VIEW_PORTAL, MANAGE_ROLES, MANAGE_PERMS, ACCESS_CONTROL,
                  CLIENTS_VIEW, POLICIES_CHANGE]:
            FeaturePermission.objects.get_or_create(codename=c, defaults={'name': c})

    def _perm(self, codename):
        return FeaturePermission.objects.get(codename=codename)

    def _role(self, slug, codenames, is_system=False):
        role = AccessRole.objects.create(slug=slug, name=slug, is_system=is_system)
        for c in codenames:
            AccessRolePermission.objects.create(role=role, permission=self._perm(c))
        return role

    def _user(self, name, codenames=None, **kw):
        u = User.objects.create_user(username=name, password='x', **kw)
        if codenames:
            role = self._role(f'{name}_role', codenames)
            UserAccessRole.objects.create(user=u, role=role)
        return u

    # -- subset guard on permission attach --------------------------------
    def test_attach_permission_subset_guard(self):
        mgr = self._user('mgr', [VIEW_PORTAL, MANAGE_PERMS, CLIENTS_VIEW])
        target = self._role('target', [])
        self.client.force_authenticate(mgr)

        # held permission -> allowed
        r = self.client.post(
            f'{BASE}/roles/{target.id}/permissions/',
            {'permission_ids': [self._perm(CLIENTS_VIEW).id]}, format='json')
        self.assertEqual(r.status_code, 200, r.content)
        self.assertTrue(target.permissions.filter(codename=CLIENTS_VIEW).exists())

        # unheld permission -> 403, nothing attached
        r = self.client.post(
            f'{BASE}/roles/{target.id}/permissions/',
            {'permission_ids': [self._perm(POLICIES_CHANGE).id]}, format='json')
        self.assertEqual(r.status_code, 403, r.content)
        self.assertFalse(target.permissions.filter(codename=POLICIES_CHANGE).exists())

    # -- is_system protection --------------------------------------------
    def test_system_role_permission_edit_blocked(self):
        su = self._user('root', is_staff=True, is_superuser=True)
        system = self._role('full_admin', [VIEW_PORTAL], is_system=True)
        self.client.force_authenticate(su)
        r = self.client.post(
            f'{BASE}/roles/{system.id}/permissions/',
            {'permission_ids': [self._perm(CLIENTS_VIEW).id]}, format='json')
        self.assertEqual(r.status_code, 403, r.content)

    def test_system_role_delete_blocked_even_for_superuser(self):
        su = self._user('root', is_staff=True, is_superuser=True)
        system = self._role('view_only', [VIEW_PORTAL], is_system=True)
        self.client.force_authenticate(su)
        r = self.client.delete(f'{BASE}/roles/{system.id}/')
        self.assertEqual(r.status_code, 403, r.content)
        self.assertTrue(AccessRole.objects.filter(id=system.id).exists())

    # -- assignment subset guard -----------------------------------------
    def test_assign_role_subset_guard(self):
        assigner = self._user('assigner', [VIEW_PORTAL, MANAGE_ROLES, CLIENTS_VIEW])
        victim = self._user('victim')
        ok_role = self._role('ok', [VIEW_PORTAL, CLIENTS_VIEW])
        bad_role = self._role('bad', [VIEW_PORTAL, POLICIES_CHANGE])
        self.client.force_authenticate(assigner)

        r = self.client.post(f'{BASE}/assignments/',
                             {'user': victim.id, 'role': ok_role.id}, format='json')
        self.assertEqual(r.status_code, 201, r.content)

        r = self.client.post(f'{BASE}/assignments/',
                             {'user': victim.id, 'role': bad_role.id}, format='json')
        self.assertEqual(r.status_code, 403, r.content)
        self.assertFalse(
            UserAccessRole.objects.filter(user=victim, role=bad_role).exists())

    # -- MeView resolver parity ------------------------------------------
    def test_me_permissions_match_resolver(self):
        user = self._user('agent', [VIEW_PORTAL, CLIENTS_VIEW])
        self.client.force_authenticate(user)
        r = self.client.get('/api/v1/auth/me/')
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(
            r.data['permissions'],
            sorted(services.get_user_permission_codenames(user)),
        )

    # -- pinned: non-staff, no view_portal -> denied ----------------------
    def test_non_staff_without_view_portal_denied(self):
        # No roles, not staff, not superuser: legacy bridge keys on is_staff so
        # it does NOT apply -> zero permissions -> portal denied.
        user = self._user('outsider')
        self.assertFalse(user.is_staff)
        self.client.force_authenticate(user)
        r = self.client.get(f'{BASE}/roles/')
        self.assertEqual(r.status_code, 403, r.content)

    # -- catalog any-of read gate ----------------------------------------
    def test_permission_catalog_any_of_gate(self):
        user = self._user('auditor', [VIEW_PORTAL, ACCESS_CONTROL])
        self.client.force_authenticate(user)
        r = self.client.get(f'{BASE}/permissions/')
        self.assertEqual(r.status_code, 200, r.content)
