"""JWT-claim impersonation for the Global Admin Portal.

Stateless impersonation: mint a token pair for the *target* user that also
carries an ``act`` (actor) claim identifying the real admin and an ``imp`` flag.
``JWTAuthentication`` resolves ``request.user`` to the target via the standard
``user_id`` claim; ImpersonationJWTAuthentication additionally surfaces the
actor as ``request.impersonator``.

Tokens are deliberately short-lived (``IMPERSONATION_TOKEN_TTL_MINUTES``) and
anchored to an ``ImpersonationSession`` row by ``jti`` so they can be revoked.
"""

from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken


def _apply_impersonation_claims(token, admin, target):
    # Target identity claims (mirror ARCUserTokenObtainPairSerializer.get_token).
    token["username"] = target.username
    token["is_staff"] = target.is_staff
    token["is_superuser"] = target.is_superuser
    token["groups"] = list(target.groups.values_list("name", flat=True))
    # Impersonation markers.
    token["imp"] = True
    token["act"] = {"id": admin.id, "username": admin.username}


def build_impersonation_token(admin, target):
    """Return (refresh, access) tokens that act as ``target`` on ``admin``'s behalf."""
    ttl_minutes = getattr(settings, "IMPERSONATION_TOKEN_TTL_MINUTES", 30)
    lifetime = timedelta(minutes=ttl_minutes)

    refresh = RefreshToken.for_user(target)
    _apply_impersonation_claims(refresh, admin, target)
    refresh.set_exp(lifetime=lifetime)

    access = refresh.access_token
    _apply_impersonation_claims(access, admin, target)
    # Access token never outlives the (short) impersonation window.
    access.set_exp(lifetime=lifetime)

    return refresh, access
