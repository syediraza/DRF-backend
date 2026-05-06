"""Transactional onboarding emails.

Each email has a pure ``build_*`` function that returns a fully-rendered payload
(``{type,label,step,recipient_role,to,subject,text,html}``) and a thin
``send_*`` wrapper that delivers it via ``deliver()``. The builders are reused
by the in-portal email preview, so what's previewed is exactly what's sent.

Delivery is gated by ``settings.SEND_ONBOARDING_EMAILS`` — when off (e.g. during
a demo), emails are rendered/previewable but never actually sent.
"""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

from .identity import resolve_request_identity
from .tokens import build_activation_url

logger = logging.getLogger("onboarding.emails")

PREVIEW_TOKEN = "PREVIEW-TOKEN"  # clearly-fake token used only for previews


def emails_enabled() -> bool:
    return bool(getattr(settings, "SEND_ONBOARDING_EMAILS", False))


def deliver(built) -> dict:
    """Send a built email unless disabled / no recipient. Returns a status dict."""
    to = [addr for addr in (built.get("to") or []) if addr]
    if not to:
        return {"sent": False, "reason": "no recipient"}
    if not emails_enabled():
        logger.info(
            "onboarding email suppressed (SEND_ONBOARDING_EMAILS off): type=%s to=%s",
            built.get("type"),
            to,
        )
        return {"sent": False, "reason": "disabled"}

    message = EmailMultiAlternatives(
        subject=built["subject"],
        body=built["text"],
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=to,
    )
    message.attach_alternative(built["html"], "text/html")
    message.send()
    return {"sent": True}


def _display_name(user_request) -> str:
    # Resolves to the form name for adds and the target user's name for
    # edit/remove (whose forms only carry the email).
    ident = resolve_request_identity(user_request)
    return ident["name"] or ident["email"] or "there"


def _admin_notification_email() -> str:
    """Configured admin inbox for user-request notifications (or '')."""
    from apps.core.models import InstanceSetting

    setting = InstanceSetting.objects.filter(key="DEFAULT_USER_REQUEST_EMAIL").first()
    return (setting.value or "").strip() if setting else ""


def _reviewer_label(reviewer) -> str:
    if reviewer is None:
        return "an administrator"
    name = f"{reviewer.first_name} {reviewer.last_name}".strip()
    return name or reviewer.username


def _request_subject(user_request) -> str:
    """Human description of the request, for emails back to the submitter."""
    who = _display_name(user_request)
    return f"{user_request.get_RequestType_display()} request for {who}"


# --------------------------------------------------------------------------
# Builders (pure — no side effects; reused by send + preview)
# --------------------------------------------------------------------------

def build_invite_email(user_request, raw_token: str) -> dict:
    activation_url = build_activation_url(raw_token)
    name = _display_name(user_request)
    ttl_hours = getattr(settings, "INVITE_TOKEN_TTL_HOURS", 72)
    affiliate = getattr(user_request.Affiliate, "AccountName", "") or "ARC"

    text_body = (
        f"Hello {name},\n\n"
        f"An account has been created for you on ARC ({affiliate}). "
        f"To finish setting up, choose your own password using the secure link "
        f"below. The link expires in {ttl_hours} hours and can be used once.\n\n"
        f"{activation_url}\n\n"
        f"If you did not expect this email, you can safely ignore it.\n\n"
        f"— The ARC Team"
    )
    html_body = (
        f"<p>Hello {name},</p>"
        f"<p>An account has been created for you on <strong>ARC</strong> "
        f"({affiliate}). To finish setting up, choose your own password using the "
        f"secure button below. The link expires in {ttl_hours} hours and can be "
        f"used once.</p>"
        f'<p><a href="{activation_url}" '
        f'style="background:#2b4890;color:#fff;padding:10px 18px;border-radius:6px;'
        f'text-decoration:none;display:inline-block">Activate your account</a></p>'
        f'<p>Or paste this link into your browser:<br>'
        f'<a href="{activation_url}">{activation_url}</a></p>'
        f"<p>If you did not expect this email, you can safely ignore it.</p>"
        f"<p>— The ARC Team</p>"
    )
    return {
        "type": "invite",
        "label": "Activation link",
        "step": "Sent to the new user when an add request is approved, a user is "
        "created without a password, or an invite is resent.",
        "recipient_role": "New user",
        "to": [user_request.Email] if user_request.Email else [],
        "subject": "Activate your ARC account",
        "text": text_body,
        "html": html_body,
    }


def build_approval_notification(user_request, reviewer) -> dict:
    who = _display_name(user_request)
    affiliate = getattr(user_request.Affiliate, "AccountName", "") or "—"
    by = _reviewer_label(reviewer)

    if user_request.RequestType == "remove":
        action_line = f"The user <strong>{who}</strong> has been deactivated."
        action_text = f"The user {who} has been deactivated."
    else:  # add
        action_line = (
            f"A new account for <strong>{who}</strong> ({user_request.Email}) was "
            f"created and emailed an activation link to set their own password."
        )
        action_text = (
            f"A new account for {who} ({user_request.Email}) was created and "
            f"emailed an activation link to set their own password."
        )

    text_body = (
        f"A {user_request.get_RequestType_display()} on ARC was approved by {by}.\n\n"
        f"Affiliate: {affiliate}\n\n"
        f"{action_text}\n\n"
        f"— ARC"
    )
    html_body = (
        f"<p>A <strong>{user_request.get_RequestType_display()}</strong> on ARC "
        f"was approved by <strong>{by}</strong>.</p>"
        f"<p>Affiliate: {affiliate}</p>"
        f"<p>{action_line}</p>"
        f"<p>— ARC</p>"
    )
    return {
        "type": "approval_notification",
        "label": "Approval notification",
        "step": "Sent to the admin inbox when an add or remove request is approved.",
        "recipient_role": "Admin inbox",
        "to": [_admin_notification_email()] if _admin_notification_email() else [],
        "subject": f"User request approved — {who}",
        "text": text_body,
        "html": html_body,
    }


def build_rejection_email(user_request, reason: str) -> dict:
    submitter = user_request.User
    to_email = getattr(submitter, "email", "") or ""
    submitter_name = (
        (f"{submitter.first_name} {submitter.last_name}".strip() or submitter.username)
        if submitter
        else "there"
    )
    descriptor = _request_subject(user_request)

    text_body = (
        f"Hello {submitter_name},\n\n"
        f"Your {descriptor} on ARC was reviewed and could not be approved.\n\n"
        f"Reason:\n{reason}\n\n"
        f"If you have questions or need to resubmit with changes, please reach "
        f"out to the ARC team.\n\n"
        f"— The ARC Team"
    )
    html_body = (
        f"<p>Hello {submitter_name},</p>"
        f"<p>Your <strong>{descriptor}</strong> on ARC was reviewed and could "
        f"not be approved.</p>"
        f"<p><strong>Reason:</strong></p>"
        f"<blockquote style=\"margin:0;padding:8px 12px;border-left:3px solid #2b4890;"
        f"background:#f5f7fb\">{reason}</blockquote>"
        f"<p>If you have questions or need to resubmit with changes, please reach "
        f"out to the ARC team.</p>"
        f"<p>— The ARC Team</p>"
    )
    return {
        "type": "rejection",
        "label": "Rejection notice",
        "step": "Sent to the requester when a request is rejected (includes the reason).",
        "recipient_role": "Requester",
        "to": [to_email] if to_email else [],
        "subject": f"Your {descriptor} was not approved",
        "text": text_body,
        "html": html_body,
    }


# --------------------------------------------------------------------------
# Send wrappers (used by services.py) — unchanged call signatures
# --------------------------------------------------------------------------

def send_invite_email(user_request, raw_token: str) -> None:
    deliver(build_invite_email(user_request, raw_token))


def send_request_approved_admin_email(user_request, reviewer) -> None:
    deliver(build_approval_notification(user_request, reviewer))


def send_request_rejected_email(user_request, reason: str) -> None:
    deliver(build_rejection_email(user_request, reason))
