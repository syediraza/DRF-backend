from rest_framework.routers import DefaultRouter

from .need_carrier_views import NeedCarrierViewSet

router = DefaultRouter()
router.register(r"", NeedCarrierViewSet, basename="need-carrier")

urlpatterns = router.urls
