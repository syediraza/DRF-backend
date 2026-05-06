from rest_framework.routers import DefaultRouter

from .account_value_views import AccountValueViewSet


router = DefaultRouter()
router.register(r"", AccountValueViewSet, basename="account-value")

urlpatterns = router.urls
