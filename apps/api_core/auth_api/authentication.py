"""Authentication that is impersonation-aware.

Behaves exactly like SimpleJWT's ``JWTAuthentication`` for normal tokens. When a
token carries the ``imp`` claim, ``request.user`` is the impersonated target
(via the standard ``user_id`` claim) and the real admin is attached as
``request.impersonator`` so audit logging can record both identities.
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework_simplejwt.authentication import JWTAuthentication

User = get_user_model()


class ImpersonationJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        """
        Authenticate the request, setting up impersonation fields on the request object.

        If the validated JWT contains an impersonation claim ('imp'), sets 'is_impersonated'
        to True and fetches the real admin ('impersonator') from the database.

        Args:
            request: The current DRF request object.

        Returns:
            tuple[User, Token] | None: Authentication tuple, or None if authentication failed.
        """
        result = super().authenticate(request)
        # Default state so views/audit can always read these attributes.
        request.is_impersonated = False
        request.impersonator = None

        if result is None:
            return result

        _user, validated_token = result
        if validated_token.get("imp"):
            actor = validated_token.get("act") or {}
            request.is_impersonated = True
            request.impersonator = User.objects.filter(id=actor.get("id")).first()

        return result
