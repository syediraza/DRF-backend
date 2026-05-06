from rest_framework.routers import DefaultRouter

from .views import MarketedPolicyViewSet

router = DefaultRouter()
router.register(r"", MarketedPolicyViewSet, basename="marketed-policy")

urlpatterns = router.urls
