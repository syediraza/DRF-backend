from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .media_views import MediaCategoryViewSet, MediaSubCategoryViewSet, MediaViewSet

router = DefaultRouter()
router.register(r"", MediaViewSet, basename="media")

category_router = DefaultRouter()
category_router.register(r"", MediaCategoryViewSet, basename="media-category")

subcategory_router = DefaultRouter()
subcategory_router.register(r"", MediaSubCategoryViewSet, basename="media-subcategory")

urlpatterns = [
    path("", include(router.urls)),
    path("categories/", include(category_router.urls)),
    path("subcategories/", include(subcategory_router.urls)),
]
