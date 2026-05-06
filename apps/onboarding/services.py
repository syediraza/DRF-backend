"""Approval/provisioning logic for affiliate user requests.

Reviewed in the Global Admin Portal. ``approve_request`` dispatches on the
request type:

  * add    -> provision a User (unusable password) + AffiliateUser link, mint an
              invite token and email the activation link. The user sets their
              own password on ARC's activation page.
  * edit   -> apply the requested role change to the target affiliate user.
  * remove -> deactivate the target affiliate user.

All paths are audited against the reviewing admin.
"""

from __future__ import annotations

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from apps.access_control.audit import write_audit_log
from apps.access_control.models import AccessAuditLog
from apps.core.models import Role, User, UserRequest
from apps.core.services import link_affiliate_user

from .emails import (
    send_invite_email,
    send_request_approved_admin_email,
    send_request_rejected_email,
)
from .identity import resolve_role_group
from .tokens import generate_invite_token, invite_expiry


def _resolve_role_id(role_name):
    """Map the request's free-text role name to a core.Role id (or None)."""
    if not role_name:
        return None
    role = Role.objects.filter(Name__iexact=role_name.strip()).first()
    return role.id if role else None


def _attach_role_group(user, role_value):
    """Attach the affiliate role's Group to the user, if it resolves."""
    group = resolve_role_group(role_value)
    if group:
        user.groups.add(group)
    return group


@transaction.atomic
def provision_activation_invite(
    user,
    *,
    reviewer=None,
    affiliate=None,
    submitted_by=None,
    note="Created via admin Add User",
):
    """Send a self-service activation invite to an already-created user.

    Used when an admin creates a user manually (no password). Records the token
    on an approved ``UserRequest`` shell so ARC's activation page can validate it
    (it resolves tokens via UserRequest), then emails the link. Status=approved
    keeps these out of the pending review queue.
    """
    raw_token, token_hash = generate_invite_token()
    req = UserRequest.objects.create(
        RequestType="add",
        Email=user.email,
        FirstName=user.first_name,
        LastName=user.last_name,
        Affiliate=affiliate,
        User=submitted_by or reviewer,
        CreatedUser=user,
        Status=UserRequest.STATUS_APPROVED,
        ReviewedBy=reviewer,
        ReviewedAt=timezone.now(),
        InviteTokenHash=token_hash,
        InviteTokenExpiresAt=invite_expiry(),
        Notes=note,
    )
    send_invite_email(req, raw_token)
    return req


def _unique_username(email):
    """Derive a unique username from the invited email address."""
    base = (email or "").strip().lower()
    if not base:
        raise serializers.ValidationError({"Email": ["Email is required to add a user."]})
    candidate = base
    suffix = 1
    while User.objects.filter(username=candidate).exists():
        suffix += 1
        candidate = f"{base}+{suffix}"
    return candidate


def _target_for_edit_remove(user_request):
    email = user_request.AffiliateUserEmail or user_request.Email
    target = User.objects.filter(email__iexact=(email or "").strip()).first()
    if target is None:
        raise serializers.ValidationError(
            {"AffiliateUserEmail": ["No user found for this email."]}
        )
    return target


@transaction.atomic
def _approve_add(user_request, reviewer, request=None):
    email = (user_request.Email or "").strip()
    if not email:
        raise serializers.ValidationError({"Email": ["Email is required to add a user."]})
    if User.objects.filter(email__iexact=email).exists():
        raise serializers.ValidationError(
            {"Email": ["A user with this email already exists."]}
        )

    user = User(
        username=_unique_username(email),
        email=email,
        first_name=user_request.FirstName or "",
        last_name=user_request.LastName or "",
        is_active=True,
        is_staff=False,
    )
    user.set_unusable_password()  # user sets it via the activation link
    user.save()

    link_affiliate_user(
        user,
        affiliate_id=user_request.Affiliate_id,
        role_id=_resolve_role_id(user_request.Role),
    )
    # Attach the selected affiliate role's Django Group (the form's "Role").
    _attach_role_group(user, user_request.Role)

    raw_token, token_hash = generate_invite_token()
    user_request.CreatedUser = user
    user_request.InviteTokenHash = token_hash
    user_request.InviteTokenExpiresAt = invite_expiry()
    user_request.Status = UserRequest.STATUS_APPROVED
    user_request.ReviewedBy = reviewer
    user_request.ReviewedAt = timezone.now()
    user_request.save()

    send_invite_email(user_request, raw_token)
    send_request_approved_admin_email(user_request, reviewer)
    _supersede_duplicate_adds(email, keep_id=user_request.id, reviewer=reviewer)

    write_audit_log(
        user=reviewer,
        action=AccessAuditLog.ACTION_INVITE_SENT,
        target_user=user,
        detail=f"Invite sent to {email} for affiliate "
        f"{getattr(user_request.Affiliate, 'AccountName', '')}",
        request=request,
    )
    return user_request


def _supersede_duplicate_adds(email, *, keep_id, reviewer):
    """Close other pending 'add' requests for the same email once one is
    provisioned, so duplicates don't linger in the queue and error on approve."""
    UserRequest.objects.filter(
        RequestType="add",
        Status=UserRequest.STATUS_PENDING,
        Email__iexact=email,
    ).exclude(id=keep_id).update(
        Status=UserRequest.STATUS_REJECTED,
        RejectionReason="Superseded — a user with this email was already provisioned.",
        ReviewedBy=reviewer,
        ReviewedAt=timezone.now(),
    )


@transaction.atomic
def mark_handled(user_request, reviewer, request=None):
    """Close an *edit* request the admin has actioned manually.

    Edits aren't provisioned by the portal (the admin changes the user directly),
    so this neutral close sends NO email to the requester.
    """
    if user_request.RequestType != "edit":
        raise serializers.ValidationError(
            {"detail": ["Only edit requests can be marked as handled."]}
        )
    if user_request.Status != UserRequest.STATUS_PENDING:
        raise serializers.ValidationError(
            {"Status": [f"Request is already {user_request.Status}."]}
        )

    user_request.Status = UserRequest.STATUS_FULFILLED
    user_request.ReviewedBy = reviewer
    user_request.ReviewedAt = timezone.now()
    user_request.save()

    write_audit_log(
        user=reviewer,
        action=AccessAuditLog.ACTION_REQUEST_APPROVED,
        target_user=_target_for_edit_remove_safe(user_request),
        detail="Edit request marked handled",
        request=request,
    )
    return user_request


def _target_for_edit_remove_safe(user_request):
    """Best-effort target lookup that never raises (for audit only)."""
    email = user_request.AffiliateUserEmail or user_request.Email
    return User.objects.filter(email__iexact=(email or "").strip()).first()


@transaction.atomic
def _approve_remove(user_request, reviewer, request=None):
    target = _target_for_edit_remove(user_request)
    target.is_active = False
    target.save(update_fields=["is_active"])
    user_request.Status = UserRequest.STATUS_FULFILLED
    user_request.ReviewedBy = reviewer
    user_request.ReviewedAt = timezone.now()
    user_request.save()

    send_request_approved_admin_email(user_request, reviewer)

    write_audit_log(
        user=reviewer,
        action=AccessAuditLog.ACTION_REQUEST_APPROVED,
        target_user=target,
        detail="Remove request fulfilled — user deactivated",
        request=request,
    )
    return user_request


def approve_request(user_request, reviewer, request=None):
    if user_request.Status not in (
        UserRequest.STATUS_PENDING,
        UserRequest.STATUS_EXPIRED,
    ):
        raise serializers.ValidationError(
            {"Status": [f"Request is already {user_request.Status}."]}
        )

    if user_request.RequestType == "edit":
        # Edits are performed by the admin directly on the user; the portal does
        # not provision them. Use mark_handled to close the request instead.
        raise serializers.ValidationError(
            {"detail": ["Edit requests are handled manually — use Mark as handled."]}
        )

    handler = {
        "add": _approve_add,
        "remove": _approve_remove,
    }.get(user_request.RequestType)
    if handler is None:
        raise serializers.ValidationError(
            {"RequestType": [f"Unsupported request type: {user_request.RequestType}"]}
        )
    return handler(user_request, reviewer, request=request)


def reject_request(user_request, reviewer, reason, request=None):
    if user_request.Status != UserRequest.STATUS_PENDING:
        raise serializers.ValidationError(
            {"Status": [f"Request is already {user_request.Status}."]}
        )
    user_request.Status = UserRequest.STATUS_REJECTED
    user_request.RejectionReason = reason
    user_request.ReviewedBy = reviewer
    user_request.ReviewedAt = timezone.now()
    user_request.save()

    # Send the admin's rejection reason back to whoever submitted the request.
    send_request_rejected_email(user_request, reason)

    write_audit_log(
        user=reviewer,
        action=AccessAuditLog.ACTION_REQUEST_REJECTED,
        target_user=user_request.CreatedUser,
        detail=f"Rejected {user_request.RequestType} request: {reason}",
        request=request,
    )
    return user_request


@transaction.atomic
def resend_invite(user_request, reviewer, request=None):
    if user_request.RequestType != "add" or user_request.CreatedUser is None:
        raise serializers.ValidationError(
            {"detail": ["Only approved add requests can have invites resent."]}
        )
    raw_token, token_hash = generate_invite_token()
    user_request.InviteTokenHash = token_hash
    user_request.InviteTokenExpiresAt = invite_expiry()
    if user_request.Status == UserRequest.STATUS_EXPIRED:
        user_request.Status = UserRequest.STATUS_APPROVED
    user_request.save(
        update_fields=["InviteTokenHash", "InviteTokenExpiresAt", "Status"]
    )
    send_invite_email(user_request, raw_token)

    write_audit_log(
        user=reviewer,
        action=AccessAuditLog.ACTION_INVITE_SENT,
        target_user=user_request.CreatedUser,
        detail="Invite resent",
        request=request,
    )
    return user_request
