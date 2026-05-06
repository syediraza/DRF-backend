from rest_framework.routers import DefaultRouter

from .views import PolicyActivityViewSet

router = DefaultRouter()
router.register(r"", PolicyActivityViewSet, basename="policy-activity")

urlpatterns = router.urls
