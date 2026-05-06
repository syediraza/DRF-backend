from django.db.models.functions import Lower
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.access_control.rest_permissions import HasFeaturePermission
from apps.access_control.permissions import ADMIN_MANAGE_USERS
from apps.core.api.pagination import CorePagination
from apps.core.models import User, UserRequest

from . import services
from .serializers import RejectSerializer, UserRequestSerializer


class UserRequestViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Admin review queue for affiliate add/edit/remove requests.

    Requests are *created* by affiliates in ARC; this portal only reviews and
    actions them, so the viewset is read-only plus explicit approve/reject
    actions. Gated on admin.manage_users.
    """

    permission_classes = [HasFeaturePermission]
    access_permission = ADMIN_MANAGE_USERS
    serializer_class = UserRequestSerializer
    pagination_class = CorePagination
    queryset = UserRequest.objects.select_related(
        "Affiliate", "User", "ReviewedBy", "CreatedUser"
    ).prefetch_related(
        # For the display_role resolver on add rows (created user's groups/roles).
        "CreatedUser__groups",
        "CreatedUser__access_roles__role",
    ).all()
    filterset_fields = ["Status", "RequestType", "Affiliate"]
    search_fields = ["Email", "FirstName", "LastName", "AffiliateUserEmail"]
    ordering_fields = ["Timestamp", "ReviewedAt", "Status"]
    ordering = ["-Timestamp"]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        rows = page if page is not None else list(queryset)

        # One query to resolve which 'add' emails already belong to a user, so
        # the serializer's existing_user flag costs no per-row lookups.
        add_emails = {
            (r.Email or "").strip().lower()
            for r in rows
            if r.RequestType == "add" and r.Email
        }
        if add_emails:
            existing_emails = set(
                User.objects.annotate(_em=Lower("email"))
                .filter(_em__in=add_emails)
                .values_list("_em", flat=True)
            )
        else:
            existing_emails = set()

        # One query to resolve the target user (name + groups) for edit/remove
        # rows, so the serializer's display_* fields cost no per-row lookups.
        target_emails = {
            (r.AffiliateUserEmail or r.Email or "").strip().lower()
            for r in rows
            if r.RequestType != "add" and (r.AffiliateUserEmail or r.Email)
        }
        if target_emails:
            target_users = {
                (u.email or "").strip().lower(): u
                for u in User.objects.annotate(_em=Lower("email"))
                .filter(_em__in=target_emails)
                .prefetch_related("groups", "access_roles__role")
            }
        else:
            target_users = {}

        serializer = self.get_serializer(
            rows,
            many=True,
            context={
                **self.get_serializer_context(),
                "existing_emails": existing_emails,
                "target_users": target_users,
            },
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        user_request = self.get_object()
        services.approve_request(user_request, request.user, request=request)
        return Response(self.get_serializer(user_request).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        user_request = self.get_object()
        payload = RejectSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        services.reject_request(
            user_request,
            request.user,
            payload.validated_data["reason"],
            request=request,
        )
        return Response(self.get_serializer(user_request).data)

    @action(detail=True, methods=["post"], url_path="resend-invite")
    def resend_invite(self, request, pk=None):
        user_request = self.get_object()
        services.resend_invite(user_request, request.user, request=request)
        return Response(self.get_serializer(user_request).data)

    @action(detail=True, methods=["post"], url_path="mark-handled")
    def mark_handled(self, request, pk=None):
        user_request = self.get_object()
        services.mark_handled(user_request, request.user, request=request)
        return Response(self.get_serializer(user_request).data)

    @action(detail=False, methods=["get"], url_path="email-config")
    def email_config(self, request):
        """Whether onboarding emails are actually delivered (for the demo banner)."""
        from apps.onboarding.emails import emails_enabled

        return Response({"emails_enabled": emails_enabled()})

    @action(detail=True, methods=["get"], url_path="email-previews")
    def email_previews(self, request, pk=None):
        """Render (never send) the emails this request would generate, labelled
        with their trigger step and recipient — for the in-portal preview."""
        from apps.onboarding import emails

        user_request = self.get_object()
        previews = []
        rtype = user_request.RequestType

        if rtype == "add":
            previews.append(emails.build_invite_email(user_request, emails.PREVIEW_TOKEN))
            previews.append(emails.build_approval_notification(user_request, request.user))
        elif rtype == "remove":
            previews.append(emails.build_approval_notification(user_request, request.user))

        # Rejection can happen for any pending request; show a placeholder reason.
        previews.append(
            emails.build_rejection_email(user_request, "<the reason you enter when rejecting>")
        )

        note = None
        if rtype == "edit":
            note = "Edit requests are closed via 'Mark as handled', which sends no email."

        return Response({
            "emails_enabled": emails.emails_enabled(),
            "note": note,
            "previews": previews,
        })
