from django.contrib.auth.models import Group
from django.db.models import Count, Exists, OuterRef
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.models import AffiliateUser, Employee, Role, User

from apps.access_control.rest_permissions import HasFeaturePermission

from .filters import EmployeeFilterSet, UserFilterSet
from .pagination import CorePagination
from .serializers import (
    AffiliateUserSummarySerializer,
    EmployeeDetailSerializer,
    EmployeeListSerializer,
    EmployeeRelatedDataSerializer,
    EmployeeSummarySerializer,
    EmployeeWriteSerializer,
    GroupDetailSerializer,
    GroupListSerializer,
    RoleDetailSerializer,
    RoleListSerializer,
    UserDetailSerializer,
    UserListSerializer,
    UserRelatedDataSerializer,
    UserWriteSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    filterset_class = UserFilterSet
    search_fields = ["username", "email", "first_name", "last_name"]
    ordering_fields = ["id", "username", "email", "first_name", "last_name", "is_staff", "is_active", "is_superuser", "date_joined", "last_login"]
    ordering = ["-date_joined"]

    def get_queryset(self):
        qs = User.objects.select_related("employee")
        if self.action == "list":
            affiliate_exists = Exists(AffiliateUser.objects.filter(User_id=OuterRef("pk")))
            qs = qs.annotate(has_affiliate=affiliate_exists)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return UserListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return UserWriteSerializer
        return UserDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_user(self, request, pk=None):
        user = self.get_object()
        serializer = UserWriteSerializer(
            user, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserDetailSerializer(user, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path=r"by-username/(?P<username>[^/.]+)")
    def by_username(self, request, username=None):
        user = get_object_or_404(self.get_queryset(), username=username)
        return Response(UserDetailSerializer(user, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path="assignable-access-roles")
    def assignable_access_roles(self, request):
        """Active portal Admin Roles for the create-user role picker. Gated by
        admin.manage_users (this viewset) so user-managers can populate it."""
        from apps.access_control.models import AccessRole

        roles = AccessRole.objects.filter(is_active=True).order_by("name").values(
            "id", "name", "slug"
        )
        return Response(list(roles))

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        user = self.get_object()
        employee = getattr(user, "employee", None)
        affiliate_profile = AffiliateUser.objects.select_related("Affiliate", "Role").filter(User=user).first()

        payload = {
            "employee_count": 1 if employee else 0,
            "affiliate_profile_count": 1 if affiliate_profile else 0,
            "employee": employee,
            "affiliate_profile": affiliate_profile,
        }
        return Response(UserRelatedDataSerializer(payload).data)


class EmployeeViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    filterset_class = EmployeeFilterSet
    search_fields = ["EpicUsername", "user__username", "user__email", "user__first_name", "user__last_name"]
    ordering_fields = ["id", "EpicUsername", "user_id", "user__username", "user__email", "user__first_name", "user__last_name"]
    ordering = ["-id"]

    def get_queryset(self):
        return Employee.objects.select_related("user").distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return EmployeeListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return EmployeeWriteSerializer
        return EmployeeDetailSerializer

    @action(detail=True, methods=["patch"], url_path="edit")
    def edit_employee(self, request, pk=None):
        employee = self.get_object()
        serializer = EmployeeWriteSerializer(employee, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(EmployeeDetailSerializer(employee, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="related")
    def related(self, request, pk=None):
        employee = self.get_object()
        affiliate_profile = (
            AffiliateUser.objects.select_related("Affiliate", "Role").filter(User=employee.user).first()
        )

        payload = {
            "affiliate_profile": affiliate_profile,
        }
        return Response(EmployeeRelatedDataSerializer(payload).data)


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    # Affiliate-facing Role (core.Role) — READ-ONLY. The create/update/delete management UI was
    # removed with the "Access Control" feature; list/retrieve remain because User Management reads
    # roles (the staff role picker in UserEditForm). Still gated as user administration.
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    search_fields = ["Name"]
    ordering_fields = ["id", "Name", "user_count"]
    ordering = ["Name"]

    def get_queryset(self):
        qs = Role.objects.all()
        if self.action == "list":
            from django.db.models import Count
            qs = qs.annotate(user_count=Count("affiliateuser"))
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return RoleListSerializer
        return RoleDetailSerializer


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    # Django auth.Group (affiliate-facing) — READ-ONLY. The create/update/delete management UI and
    # the `all_permissions` endpoint were removed with the "Access Control" feature; list/retrieve
    # remain because affiliate user create/edit reads groups (the group picker). Gated as user admin.
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.manage_users'
    pagination_class = CorePagination
    search_fields = ["name"]
    ordering_fields = ["id", "name", "user_count"]
    ordering = ["name"]

    def get_queryset(self):
        qs = Group.objects.all()
        if self.action == "list":
            qs = qs.annotate(user_count=Count("user"))
        else:
            qs = qs.prefetch_related("permissions__content_type")
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return GroupListSerializer
        return GroupDetailSerializer
