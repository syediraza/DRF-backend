from rest_framework.routers import DefaultRouter

from .views import CompanyViewSet
from .company_subcode_views import SubcodeViewSet, SubcodeTypeViewSet, SubcodeStatusViewSet

router = DefaultRouter()
router.register(r"subcodes", SubcodeViewSet, basename="subcode")
router.register(r"subcode-types", SubcodeTypeViewSet, basename="subcode-type")
router.register(r"subcode-statuses", SubcodeStatusViewSet, basename="subcode-status")
router.register(r"", CompanyViewSet, basename="company")

urlpatterns = router.urls
