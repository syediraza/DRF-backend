from rest_framework.routers import DefaultRouter

from .custom_form_views import FormCategoryViewSet

router = DefaultRouter()
router.register("", FormCategoryViewSet, basename="form-category")

urlpatterns = router.urls
