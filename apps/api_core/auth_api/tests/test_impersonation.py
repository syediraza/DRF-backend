"""
Impersonation tests (portal JWT impersonation).

Run with:
  python manage.py test apps.api_core.auth_api --settings=config.settings.test
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.access_control.models import (
    AccessAuditLog,
    FeaturePermission,
    ImpersonationSession,
)
from apps.access_control.permissions import ADMIN_IMPERSONATE_USERS
from apps.access_control.tests._schema import create_access_control_schema
from apps.api_core.auth_api.authentication import ImpersonationJWTAuthentication
from apps.api_core.auth_api.impersonation import build_impersonation_token
from apps.api_core.auth_api.impersonation_views import ImpersonateStartView

User = get_user_model()


class TokenBuilderTests(TestCase):
    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def test_token_carries_actor_and_target_claims(self):
        admin = User.objects.create_user(username="admin", password="x", is_staff=True)
        target = User.objects.create_user(username="target", password="x")
        refresh, access = build_impersonation_token(admin, target)

        for token in (refresh, access):
            self.assertTrue(token["imp"])
            self.assertEqual(token["act"], {"id": admin.id, "username": admin.username})
            self.assertEqual(token["username"], "target")
        # request.user resolves to the TARGET via the standard user_id claim.
        self.assertEqual(int(access["user_id"]), target.id)

    def test_authentication_attaches_impersonator(self):
        admin = User.objects.create_user(username="admin2", password="x", is_staff=True)
        target = User.objects.create_user(username="target2", password="x")
        _refresh, access = build_impersonation_token(admin, target)

        factory = APIRequestFactory()
        request = factory.get("/api/v1/auth/me/", HTTP_AUTHORIZATION=f"Bearer {access}")
        user, _token = ImpersonationJWTAuthentication().authenticate(request)

        self.assertEqual(user.id, target.id)
        self.assertTrue(request.is_impersonated)
        self.assertEqual(request.impersonator.id, admin.id)


class ImpersonateStartGuardTests(TestCase):
    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        self.factory = APIRequestFactory()
        FeaturePermission.objects.get_or_create(
            codename=ADMIN_IMPERSONATE_USERS, defaults={"name": "imp"}
        )
        # Superuser bypasses RBAC, so it's the simplest authorized actor here.
        self.admin = User.objects.create_user(
            username="adm", password="x", is_staff=True, is_superuser=True
        )

    def _post(self, body):
        request = self.factory.post("/api/v1/auth/impersonate/", body, format="json")
        force_authenticate(request, user=self.admin)
        return ImpersonateStartView.as_view()(request)

    def test_cannot_impersonate_self(self):
        resp = self._post({"user_id": self.admin.id})
        self.assertEqual(resp.status_code, 400)

    def test_cannot_impersonate_superuser(self):
        su = User.objects.create_user(
            username="su", password="x", is_superuser=True, is_active=True
        )
        resp = self._post({"user_id": su.id})
        self.assertEqual(resp.status_code, 400)

    def test_cannot_impersonate_inactive(self):
        inactive = User.objects.create_user(
            username="ghost", password="x", is_active=False
        )
        resp = self._post({"user_id": inactive.id})
        self.assertEqual(resp.status_code, 400)

    def test_cannot_impersonate_non_staff(self):
        # Affiliate users (not staff) have no portal access — staff-only here.
        affiliate = User.objects.create_user(
            username="affiliate", password="x", is_active=True, is_staff=False
        )
        resp = self._post({"user_id": affiliate.id})
        self.assertEqual(resp.status_code, 400)

    def test_success_creates_session_and_audit(self):
        target = User.objects.create_user(
            username="staffer", password="x", is_active=True, is_staff=True
        )
        resp = self._post({"user_id": target.id, "reason": "debugging"})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.data["impersonating"])
        self.assertIn("access", resp.data)
        self.assertTrue(
            ImpersonationSession.objects.filter(
                impersonator=self.admin, target=target, is_active=True
            ).exists()
        )
        self.assertTrue(
            AccessAuditLog.objects.filter(
                action=AccessAuditLog.ACTION_IMPERSONATE_START, target_user=target
            ).exists()
        )
