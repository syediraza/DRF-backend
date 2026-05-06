from rest_framework.routers import DefaultRouter

from .product_views import ProductCategoryViewSet

router = DefaultRouter()
router.register(r"", ProductCategoryViewSet, basename="product-category")

urlpatterns = router.urls
