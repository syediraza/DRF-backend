from rest_framework.routers import DefaultRouter

from .contact_type_views import ContactTypeViewSet

router = DefaultRouter()
router.register(r"", ContactTypeViewSet, basename="contact-type")

urlpatterns = router.urls
