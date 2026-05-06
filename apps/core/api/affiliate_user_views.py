from rest_framework import viewsets

from apps.core.models import AffiliateUser

from .affiliate_user_filters import AffiliateUserFilterSet
from .affiliate_user_serializers import AffiliateUserListSerializer
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class AffiliateUserViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    filterset_class = AffiliateUserFilterSet
    search_fields = [
        "User__username",
        "User__email",
        "User__first_name",
        "User__last_name",
        "Affiliate__AccountName",
        "Role__Name",
    ]
    ordering_fields = [
        "id",
        "User__username",
        "User__email",
        "User__first_name",
        "User__last_name",
        "User__is_active",
        "Affiliate__AccountName",
        "Role__Name",
    ]
    ordering = ["-id"]

    def get_queryset(self):
        return (
            AffiliateUser.objects
            .select_related("User", "Affiliate", "Role")
            .distinct()
        )

    def get_serializer_class(self):
        return AffiliateUserListSerializer
