from rest_framework import viewsets

from apps.core.models import Media, MediaCategory, MediaSubCategory

from .media_filters import MediaFilterSet
from .media_serializers import (
    MediaCategorySerializer,
    MediaDetailSerializer,
    MediaListSerializer,
    MediaSubCategoryDetailSerializer,
    MediaSubCategoryListSerializer,
    MediaSubCategoryWriteSerializer,
    MediaWriteSerializer,
)
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class MediaViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'media')
    pagination_class = CorePagination
    filterset_class = MediaFilterSet
    search_fields = [
        "Name",
        "Description",
        "MediaSubCategory__Name",
        "MediaSubCategory__MediaCategory__Name",
    ]
    ordering_fields = [
        "id",
        "Name",
        "Description",
        "Active",
        "Order",
    ]
    ordering = ["Order"]

    def get_queryset(self):
        return (
            Media.objects
            .select_related("MediaSubCategory__MediaCategory")
            .distinct()
        )

    def get_serializer_class(self):
        if self.action == "list":
            return MediaListSerializer
        if self.action in ("create", "update", "partial_update"):
            return MediaWriteSerializer
        return MediaDetailSerializer


class MediaCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'mediacategory')
    pagination_class = CorePagination
    search_fields = ["Name"]
    ordering_fields = ["id", "Name"]
    ordering = ["Name"]
    queryset = MediaCategory.objects.all()

    def get_serializer_class(self):
        return MediaCategorySerializer


class MediaSubCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'mediasubcategory')
    pagination_class = CorePagination
    search_fields = ["Name", "MediaCategory__Name"]
    ordering_fields = ["id", "Name"]
    ordering = ["Name"]
    queryset = MediaSubCategory.objects.select_related("MediaCategory").all()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return MediaSubCategoryWriteSerializer
        if self.action == "list":
            return MediaSubCategoryListSerializer
        return MediaSubCategoryDetailSerializer
