from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .quick_link_views import QuickLinkViewSet


router = DefaultRouter()
router.register("", QuickLinkViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
