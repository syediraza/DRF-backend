from rest_framework.routers import DefaultRouter

from .custom_form_views import CustomFormViewSet, FormCategoryViewSet, FormSubCategoryViewSet

router = DefaultRouter()
router.register(r"custom-forms", CustomFormViewSet, basename="custom-form")
router.register(r"form-categories", FormCategoryViewSet, basename="form-category")
router.register(r"form-sub-categories", FormSubCategoryViewSet, basename="form-sub-category")

urlpatterns = router.urls
