from rest_framework.permissions import BasePermission


ADMIN_GROUPS = {
    "Panorama Staff Full Admin",
    "Panorama Staff Limited Admin",
    "Panorama Staff View Only",
}

READ_ONLY_GROUPS = {
    "Panorama Staff View Only",
}


class IsGlobalAdminCompanyUser(BasePermission):
    """Allows only staff/superuser or configured admin groups (same rules as broker/client APIs)."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if user.is_superuser or user.is_staff:
            return True

        user_groups = set(user.groups.values_list("name", flat=True))
        if not (user_groups & ADMIN_GROUPS):
            return False

        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            return not bool(user_groups & READ_ONLY_GROUPS)

        return True
