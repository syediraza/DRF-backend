from rest_framework.routers import DefaultRouter

from .affiliate_user_views import AffiliateUserViewSet

router = DefaultRouter()
router.register(r"", AffiliateUserViewSet, basename="affiliate-user")

urlpatterns = router.urls
