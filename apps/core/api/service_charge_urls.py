from rest_framework.routers import DefaultRouter

from .service_charge_views import ServiceChargeCategoryViewSet, ServiceChargeDefinitionViewSet

router = DefaultRouter()
router.register(r"categories", ServiceChargeCategoryViewSet, basename="service-charge-category")
router.register(r"definitions", ServiceChargeDefinitionViewSet, basename="service-charge-definition")

urlpatterns = router.urls

