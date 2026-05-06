from django.urls import path
from rest_framework.routers import SimpleRouter

from .notification_views import (
    NotificationCategoryViewSet,
    NotificationSectionListView,
    NotificationTagViewSet,
    NotificationViewSet,
)

cat_tag_router = SimpleRouter()
cat_tag_router.register("notification-categories", NotificationCategoryViewSet, basename="notification-category")
cat_tag_router.register("notification-tags", NotificationTagViewSet, basename="notification-tag")

notification_list = NotificationViewSet.as_view({"get": "list", "post": "create"})
notification_detail = NotificationViewSet.as_view({
    "get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy",
})
notification_mark_read = NotificationViewSet.as_view({"patch": "mark_as_read"})

urlpatterns = [
    path("notification-sections/", NotificationSectionListView.as_view({"get": "list"}), name="notification-sections"),
    path("", notification_list, name="notification-list"),
    path("<int:pk>/", notification_detail, name="notification-detail"),
    path("<int:pk>/mark-read/", notification_mark_read, name="notification-mark-read"),
] + cat_tag_router.urls
