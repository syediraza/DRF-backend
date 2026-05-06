from rest_framework.routers import DefaultRouter

from .driver_views import DriverViewSet


router = DefaultRouter()
router.register(r"", DriverViewSet, basename="driver")

urlpatterns = router.urls
