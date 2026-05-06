"""
Onboarding approval-flow tests.

Run with:
  python manage.py test apps.onboarding --settings=config.settings.test
"""

import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from rest_framework import serializers

from apps.access_control.models import AccessAuditLog
from apps.access_control.tests._schema import create_access_control_schema
from apps.core.models import InstanceSetting, UserRequest
from apps.onboarding import services
from apps.onboarding.tokens import (
    generate_invite_token,
    hash_invite_token,
)

User = get_user_model()


class TokenTests(TestCase):
    def test_hash_is_deterministic_and_matches_generated(self):
        raw, token_hash = generate_invite_token()
        self.assertEqual(hash_invite_token(raw), token_hash)
        self.assertNotEqual(raw, token_hash)
        self.assertEqual(len(token_hash), 64)


class ManualCreateInviteTests(TestCase):
    """UserWriteSerializer: manual admin create -> activation invite + roles."""

    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        from rest_framework.test import APIRequestFactory

        self.admin = User.objects.create_user(
            username="creator", password="x", is_staff=True, is_superuser=True
        )
        request = APIRequestFactory().post("/api/v1/users/")
        request.user = self.admin
        self.context = {"request": request}

    def _create(self, **data):
        from apps.core.api.serializers import UserWriteSerializer

        serializer = UserWriteSerializer(data=data, context=self.context)
        serializer.is_valid(raise_exception=True)
        return serializer.save()

    def test_create_without_password_sends_activation_invite(self):
        user = self._create(
            username="newstaff", email="newstaff@example.com",
            first_name="New", last_name="Staff", is_staff=True,
        )
        self.assertFalse(user.has_usable_password())
        # One activation email containing the ARC activation link.
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["newstaff@example.com"])
        self.assertIn("/accounts/activate/", mail.outbox[0].body)
        # An approved UserRequest shell anchors the token.
        req = UserRequest.objects.get(CreatedUser=user)
        self.assertEqual(req.Status, UserRequest.STATUS_APPROVED)
        self.assertIsNotNone(req.InviteTokenHash)

    def test_create_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username="existing", email="Taken@example.com", password="x"
        )
        with self.assertRaises(serializers.ValidationError) as ctx:
            self._create(username="newstaff", email="taken@example.com")
        self.assertIn("email", ctx.exception.detail)

    def test_create_staff_with_access_role_assigns_and_audits(self):
        from apps.access_control.models import AccessAuditLog, AccessRole, UserAccessRole

        role = AccessRole.objects.create(slug="data-services", name="Data Services")
        user = self._create(
            username="rolestaff", email="rolestaff@example.com",
            is_staff=True, access_roles=[role.id],
        )
        self.assertTrue(UserAccessRole.objects.filter(user=user, role=role).exists())
        self.assertTrue(
            AccessAuditLog.objects.filter(
                action=AccessAuditLog.ACTION_GRANT_ROLE, target_user=user
            ).exists()
        )


class ApprovalFlowTests(TestCase):
    @classmethod
    def setUpClass(cls):
        create_access_control_schema()
        super().setUpClass()

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", password="x", is_staff=True, is_superuser=True
        )

    def _add_request(self, email="newuser@example.com"):
        return UserRequest.objects.create(
            RequestType="add",
            Email=email,
            FirstName="New",
            LastName="User",
            Status=UserRequest.STATUS_PENDING,
        )

    def test_approve_add_creates_user_and_emails_invite(self):
        req = self._add_request()
        services.approve_request(req, self.admin)
        req.refresh_from_db()

        # User provisioned with an unusable password (set via the invite link).
        user = req.CreatedUser
        self.assertIsNotNone(user)
        self.assertFalse(user.has_usable_password())
        self.assertTrue(user.is_active)
        self.assertEqual(req.Status, UserRequest.STATUS_APPROVED)
        self.assertIsNotNone(req.InviteTokenHash)
        self.assertIsNotNone(req.InviteTokenExpiresAt)

        # Exactly one invite email, whose link carries a token hashing to the
        # stored hash (proves ARC's activation page can validate it).
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        match = re.search(r"/accounts/activate/([^/\s]+)/", body)
        self.assertIsNotNone(match)
        raw_token = match.group(1)
        self.assertEqual(hash_invite_token(raw_token), req.InviteTokenHash)

        # Audit trail.
        self.assertTrue(
            AccessAuditLog.objects.filter(
                action=AccessAuditLog.ACTION_INVITE_SENT, target_user=user
            ).exists()
        )

    def test_approve_add_rejects_duplicate_email(self):
        User.objects.create_user(username="dupe", email="dupe@example.com", password="x")
        req = self._add_request(email="dupe@example.com")
        with self.assertRaises(serializers.ValidationError):
            services.approve_request(req, self.admin)

    def test_double_approve_is_blocked(self):
        req = self._add_request()
        services.approve_request(req, self.admin)
        req.refresh_from_db()
        with self.assertRaises(serializers.ValidationError):
            services.approve_request(req, self.admin)

    @override_settings(SEND_ONBOARDING_EMAILS=False)
    def test_emails_suppressed_when_disabled_but_still_buildable(self):
        from apps.onboarding.emails import build_invite_email

        req = self._add_request()
        services.approve_request(req, self.admin)
        req.refresh_from_db()
        # Provisioning still happens; only delivery is suppressed.
        self.assertEqual(req.Status, UserRequest.STATUS_APPROVED)
        self.assertIsNotNone(req.CreatedUser)
        self.assertEqual(len(mail.outbox), 0)
        # The email still renders fully (this is what the preview shows).
        built = build_invite_email(req, "TOK")
        self.assertEqual(built["to"], [req.Email])
        self.assertIn("/accounts/activate/TOK/", built["html"])
        self.assertEqual(built["recipient_role"], "New user")

    def test_reject_sets_status_and_reason_and_emails_submitter(self):
        submitter = User.objects.create_user(
            username="affiliate-pm", email="pm@broker.example", password="x"
        )
        req = self._add_request()
        req.User = submitter
        req.save(update_fields=["User"])

        services.reject_request(req, self.admin, "Not a real broker")
        req.refresh_from_db()
        self.assertEqual(req.Status, UserRequest.STATUS_REJECTED)
        self.assertEqual(req.RejectionReason, "Not a real broker")
        self.assertTrue(
            AccessAuditLog.objects.filter(
                action=AccessAuditLog.ACTION_REQUEST_REJECTED
            ).exists()
        )
        # The submitter is emailed the rejection reason.
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ["pm@broker.example"])
        self.assertIn("Not a real broker", msg.body)

    def test_resend_invite_rotates_token(self):
        req = self._add_request()
        services.approve_request(req, self.admin)
        req.refresh_from_db()
        first_hash = req.InviteTokenHash

        services.resend_invite(req, self.admin)
        req.refresh_from_db()
        self.assertNotEqual(req.InviteTokenHash, first_hash)
        self.assertEqual(len(mail.outbox), 2)

    def test_approving_one_supersedes_duplicate_pending_adds(self):
        # Two pending add requests for the same email; approving one closes the other.
        r1 = self._add_request(email="dupe@example.com")
        r2 = self._add_request(email="dupe@example.com")
        services.approve_request(r1, self.admin)
        r1.refresh_from_db()
        r2.refresh_from_db()
        self.assertEqual(r1.Status, UserRequest.STATUS_APPROVED)
        self.assertEqual(r2.Status, UserRequest.STATUS_REJECTED)
        self.assertIn("Superseded", r2.RejectionReason)

    def test_existing_user_flag_in_serializer(self):
        from apps.onboarding.serializers import UserRequestSerializer

        User.objects.create_user(username="taken", email="taken@example.com", password="x")
        taken_req = self._add_request(email="taken@example.com")
        free_req = self._add_request(email="free@example.com")
        self.assertTrue(UserRequestSerializer(taken_req).data["existing_user"])
        self.assertFalse(UserRequestSerializer(free_req).data["existing_user"])

    def test_edit_remove_display_user_type_and_role_fallback(self):
        from django.contrib.auth.models import Group
        from apps.onboarding.serializers import UserRequestSerializer

        # Affiliate target with the standard role group -> Affiliate + "Principal".
        principal = Group.objects.create(name="Affiliate Principal")
        aff = User.objects.create_user(
            username="aff", email="aff@example.com", password="x"
        )
        aff.groups.add(principal)
        aff_req = UserRequest.objects.create(
            RequestType="remove", AffiliateUserEmail="aff@example.com",
            Status=UserRequest.STATUS_PENDING,
        )
        aff_data = UserRequestSerializer(aff_req).data
        self.assertEqual(aff_data["display_user_type"], "affiliate")
        self.assertEqual(aff_data["display_role"], "Principal")

        # Staff target with a non-standard group -> Staff + the group name (no blank).
        other = Group.objects.create(name="Panorama Staff Full Admin")
        staff = User.objects.create_user(
            username="stf", email="stf@example.com", password="x", is_staff=True
        )
        staff.groups.add(other)
        staff_req = UserRequest.objects.create(
            RequestType="edit", AffiliateUserEmail="stf@example.com",
            Status=UserRequest.STATUS_PENDING,
        )
        staff_data = UserRequestSerializer(staff_req).data
        self.assertEqual(staff_data["display_user_type"], "staff")
        self.assertEqual(staff_data["display_role"], "Panorama Staff Full Admin")

    def test_admin_created_staff_shows_access_role(self):
        from apps.access_control.models import AccessRole, UserAccessRole
        from apps.onboarding.serializers import UserRequestSerializer

        role = AccessRole.objects.create(slug="full-admin", name="Full Admin")
        staff = User.objects.create_user(
            username="newstaff", email="newstaff@example.com", password="x", is_staff=True
        )
        UserAccessRole.objects.create(user=staff, role=role)
        # Admin-created shell: add request, no form Role, CreatedUser set.
        req = UserRequest.objects.create(
            RequestType="add",
            Email="newstaff@example.com",
            CreatedUser=staff,
            Status=UserRequest.STATUS_APPROVED,
            Notes="Created via admin Add User",
        )
        data = UserRequestSerializer(req).data
        self.assertEqual(data["display_user_type"], "staff")
        self.assertEqual(data["display_role"], "Full Admin")

    def test_approve_add_attaches_role_group(self):
        from django.contrib.auth.models import Group

        Group.objects.create(name="Affiliate Principal")
        req = self._add_request(email="principal@example.com")
        req.Role = "Principal"  # short form label submitted by the affiliate form
        req.save(update_fields=["Role"])

        services.approve_request(req, self.admin)
        req.refresh_from_db()
        self.assertTrue(
            req.CreatedUser.groups.filter(name="Affiliate Principal").exists()
        )

    def test_remove_request_deactivates_user(self):
        target = User.objects.create_user(
            username="victim", email="victim@example.com", password="x", is_active=True
        )
        req = UserRequest.objects.create(
            RequestType="remove",
            AffiliateUserEmail="victim@example.com",
            Status=UserRequest.STATUS_PENDING,
        )
        services.approve_request(req, self.admin)
        target.refresh_from_db()
        req.refresh_from_db()
        self.assertFalse(target.is_active)
        self.assertEqual(req.Status, UserRequest.STATUS_FULFILLED)

    def _edit_request(self, email="victim@example.com"):
        return UserRequest.objects.create(
            RequestType="edit",
            AffiliateUserEmail=email,
            Role="Principal",
            Status=UserRequest.STATUS_PENDING,
        )

    def test_approve_add_notifies_admin_inbox_without_link(self):
        InstanceSetting.objects.create(
            key="DEFAULT_USER_REQUEST_EMAIL", value="ops@arc.example"
        )
        req = self._add_request()
        services.approve_request(req, self.admin)

        # Two emails: the user's invite (with link) and the admin notice (no link).
        self.assertEqual(len(mail.outbox), 2)
        by_to = {m.to[0]: m for m in mail.outbox}
        self.assertIn("newuser@example.com", by_to)
        self.assertIn("ops@arc.example", by_to)
        self.assertIn("/accounts/activate/", by_to["newuser@example.com"].body)
        self.assertNotIn("/accounts/activate/", by_to["ops@arc.example"].body)

    def test_approve_edit_is_blocked(self):
        req = self._edit_request()
        with self.assertRaises(serializers.ValidationError):
            services.approve_request(req, self.admin)

    def test_mark_handled_closes_edit_without_email(self):
        req = self._edit_request()
        services.mark_handled(req, self.admin)
        req.refresh_from_db()
        self.assertEqual(req.Status, UserRequest.STATUS_FULFILLED)
        self.assertEqual(len(mail.outbox), 0)

    def test_mark_handled_rejects_non_edit(self):
        req = self._add_request()
        with self.assertRaises(serializers.ValidationError):
            services.mark_handled(req, self.admin)

    def test_edit_remove_identity_resolved_from_target_user(self):
        from django.contrib.auth.models import Group
        from apps.onboarding.serializers import UserRequestSerializer

        group = Group.objects.create(name="Affiliate Principal")
        target = User.objects.create_user(
            username="jdoe",
            email="jdoe@broker.example",
            password="x",
            first_name="John",
            last_name="Doe",
        )
        target.groups.add(group)

        req = UserRequest.objects.create(
            RequestType="remove",
            AffiliateUserEmail="jdoe@broker.example",
            Status=UserRequest.STATUS_PENDING,
        )
        # Form carried no name/role, but the serializer derives them.
        data = UserRequestSerializer(req).data
        self.assertEqual(data["display_name"], "John Doe")
        self.assertEqual(data["display_email"], "jdoe@broker.example")
        self.assertEqual(data["display_role"], "Principal")

        # The approval email names the target user (not "there") and has no link.
        InstanceSetting.objects.create(
            key="DEFAULT_USER_REQUEST_EMAIL", value="ops@arc.example"
        )
        services.approve_request(req, self.admin)
        self.assertEqual(len(mail.outbox), 1)
        admin_msg = mail.outbox[0]
        self.assertEqual(admin_msg.to, ["ops@arc.example"])
        self.assertIn("John Doe", admin_msg.body)
        self.assertNotIn("/accounts/activate/", admin_msg.body)
