"""Start/stop impersonation endpoints (portal JWT impersonation)."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.access_control.audit import write_audit_log
from apps.access_control.models import AccessAuditLog, ImpersonationSession
from apps.access_control.permissions import ADMIN_IMPERSONATE_USERS
from apps.access_control.rest_permissions import HasFeaturePermission

from .impersonation import build_impersonation_token

User = get_user_model()


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class ImpersonateStartView(APIView):
    permission_classes = [HasFeaturePermission]
    access_permission = ADMIN_IMPERSONATE_USERS
    # HasFeaturePermission reads `action`; APIViews don't set one, so declare it.
    action = "create"

    def post(self, request):
        admin = request.user

        # No nested impersonation: an impersonation token can't start another.
        if getattr(request, "is_impersonated", False) or (
            request.auth is not None and request.auth.get("imp")
        ):
            return Response(
                {"detail": "Cannot impersonate while already impersonating."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user_id = request.data.get("user_id")
        reason = (request.data.get("reason") or "").strip()
        if not user_id:
            return Response(
                {"user_id": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target = User.objects.filter(id=user_id).first()
        if target is None:
            return Response(
                {"user_id": ["User not found."]}, status=status.HTTP_404_NOT_FOUND
            )
        if target.id == admin.id:
            return Response(
                {"detail": "You cannot impersonate yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not target.is_active:
            return Response(
                {"detail": "Cannot impersonate an inactive user."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if target.is_superuser:
            return Response(
                {"detail": "Superusers cannot be impersonated."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # The admin portal is staff-only: affiliate users have no portal access,
        # so impersonating them here is meaningless. They are impersonated in ARC
        # (session hijack) instead.
        if not target.is_staff:
            return Response(
                {"detail": "Only staff users can be impersonated in the admin portal."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        refresh, access = build_impersonation_token(admin, target)

        ImpersonationSession.objects.create(
            impersonator=admin,
            target=target,
            ip_address=_client_ip(request),
            jti=str(refresh.get("jti", "")),
            is_active=True,
            reason=reason,
        )
        write_audit_log(
            user=admin,
            action=AccessAuditLog.ACTION_IMPERSONATE_START,
            target_user=target,
            detail=f"Portal impersonation started{f': {reason}' if reason else ''}",
            request=request,
        )

        return Response(
            {
                "access": str(access),
                "refresh": str(refresh),
                "impersonating": True,
                "impersonator": {"id": admin.id, "username": admin.username},
                "user": {
                    "id": target.id,
                    "username": target.username,
                    "email": target.email,
                    "first_name": target.first_name,
                    "last_name": target.last_name,
                    "is_staff": target.is_staff,
                    "is_superuser": target.is_superuser,
                    "groups": list(target.groups.values_list("name", flat=True)),
                },
            }
        )


class ImpersonateStopView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # While impersonating, request.user is the target and request.impersonator
        # is the real admin (set by ImpersonationJWTAuthentication).
        admin = getattr(request, "impersonator", None)
        target = request.user

        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                RefreshToken(refresh_token).blacklist()
            except TokenError:
                pass

        # End active session(s) for this target. We match on target rather than
        # jti because refresh-token rotation changes the jti mid-session.
        ImpersonationSession.objects.filter(is_active=True, target=target).update(
            is_active=False, ended_at=timezone.now()
        )

        write_audit_log(
            user=admin or target,
            action=AccessAuditLog.ACTION_IMPERSONATE_STOP,
            target_user=target,
            detail="Portal impersonation ended",
            request=request,
        )
        return Response({"detail": "Impersonation ended."}, status=status.HTTP_200_OK)
