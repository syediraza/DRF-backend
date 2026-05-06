from django.urls import path
from rest_framework.routers import DefaultRouter

from .changelog_views import ChangelogVersionViewSet, ChangelogItemViewSet


router = DefaultRouter()
router.register("", ChangelogVersionViewSet, basename="changelog-version")

items_list = ChangelogItemViewSet.as_view({"get": "list", "post": "create"})
items_detail = ChangelogItemViewSet.as_view({
    "get": "retrieve", "patch": "partial_update", "delete": "destroy"
})

urlpatterns = [
    path("<int:version_pk>/items/", items_list, name="changelog-item-list"),
    path("<int:version_pk>/items/<int:pk>/", items_detail, name="changelog-item-detail"),
] + router.urls
