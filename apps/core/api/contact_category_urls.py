from rest_framework.routers import DefaultRouter

from .contact_category_views import ContactCategoryViewSet

router = DefaultRouter()
router.register(r"", ContactCategoryViewSet, basename="contact-category")

urlpatterns = router.urls
