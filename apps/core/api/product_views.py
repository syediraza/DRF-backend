from rest_framework import viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from apps.core.models import Product, ProductCategory

from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .product_filters import ProductFilterSet
from .product_serializers import (
    ProductCategorySerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductWriteSerializer,
)


class ProductViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'product')
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    pagination_class = CorePagination
    filterset_class = ProductFilterSet
    search_fields = [
        "title",
        "short_description",
    ]
    ordering_fields = [
        "id",
        "title",
        "is_published",
        "created_at",
        "updated_at",
    ]
    ordering = ["-updated_at"]

    def get_queryset(self):
        return Product.objects.all().distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return ProductListSerializer
        if self.action in ("create", "update", "partial_update"):
            return ProductWriteSerializer
        return ProductDetailSerializer


class ProductCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'productcategory')
    pagination_class = CorePagination
    queryset = ProductCategory.objects.all().order_by("name")
    serializer_class = ProductCategorySerializer
    search_fields = ["name"]
    ordering_fields = ["id", "name"]
    ordering = ["name"]
