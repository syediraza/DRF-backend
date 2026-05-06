from rest_framework.routers import DefaultRouter

from .custom_form_views import FormSubCategoryViewSet

router = DefaultRouter()
router.register("", FormSubCategoryViewSet, basename="form-sub-category")

urlpatterns = router.urls
