from rest_framework.routers import DefaultRouter

from .corporate_contact_views import CorporateContactViewSet

router = DefaultRouter()
router.register(r"", CorporateContactViewSet, basename="corporate-contact")

urlpatterns = router.urls
