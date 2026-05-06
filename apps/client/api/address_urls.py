from rest_framework.routers import DefaultRouter

from .address_views import AddressViewSet


router = DefaultRouter()
router.register(r"", AddressViewSet, basename="address")

urlpatterns = router.urls
