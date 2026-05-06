"""Single-use invite-token generation and hashing.

Only the SHA-256 hash is persisted on ``UserRequest.InviteTokenHash``; the raw
token lives solely in the emailed link. ARC's ``core.onboarding.hash_invite_token``
uses an identical scheme so the page it serves can validate what we mint here.
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.utils import timezone


def hash_invite_token(raw_token: str) -> str:
    """Return the SHA-256 hex digest stored in UserRequest.InviteTokenHash."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_invite_token() -> tuple[str, str]:
    """Return (raw_token, token_hash). Persist the hash, email the raw token."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_invite_token(raw)


def invite_expiry():
    """Return the expiry datetime for a freshly issued invite token."""
    hours = getattr(settings, "INVITE_TOKEN_TTL_HOURS", 72)
    return timezone.now() + timedelta(hours=hours)


def build_activation_url(raw_token: str) -> str:
    """Absolute URL of the ARC (affiliate-facing) set-password page."""
    base = getattr(settings, "ARC_BASE_URL", "").rstrip("/")
    return f"{base}/accounts/activate/{raw_token}/"
