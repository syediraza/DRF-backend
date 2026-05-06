from rest_framework.routers import DefaultRouter

from .views import (
    AccessAuditLogViewSet,
    AccessRoleViewSet,
    FeaturePermissionViewSet,
    UserAccessRoleViewSet,
)

router = DefaultRouter()
router.register(r'roles', AccessRoleViewSet, basename='access-role')
router.register(r'permissions', FeaturePermissionViewSet, basename='access-permission')
router.register(r'assignments', UserAccessRoleViewSet, basename='access-assignment')
router.register(r'audit-log', AccessAuditLogViewSet, basename='access-audit-log')

urlpatterns = router.urls
