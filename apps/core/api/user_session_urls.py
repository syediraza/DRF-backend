from rest_framework.routers import DefaultRouter

from .user_session_views import UserSessionViewSet

router = DefaultRouter()
router.register(r"", UserSessionViewSet, basename="user-session")

urlpatterns = router.urls
