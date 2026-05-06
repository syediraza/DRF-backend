from rest_framework.routers import DefaultRouter

from .webinar_views import WebinarViewSet

router = DefaultRouter()
router.register(r"", WebinarViewSet, basename="webinar")

urlpatterns = router.urls
