from rest_framework import viewsets

from apps.core.models import CustomForm, FormCategory, FormSubCategory

from .custom_form_filters import CustomFormFilterSet
from .custom_form_serializers import (
    CustomFormDetailSerializer,
    CustomFormListSerializer,
    CustomFormWriteSerializer,
    FormCategorySerializer,
    FormSubCategorySerializer,
)
from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission


class CustomFormViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'customform')
    pagination_class = CorePagination
    filterset_class = CustomFormFilterSet
    search_fields = [
        "Title",
        "TypeID",
        "URL",
    ]
    ordering_fields = [
        "id",
        "Title",
        "Description",
        "Type",
        "TypeID",
        "URL",
    ]
    ordering = ["Title"]

    def get_queryset(self):
        return (
            CustomForm.objects
            .prefetch_related("FormSubCategories__Category")
            .distinct()
        )

    def get_serializer_class(self):
        if self.action == "list":
            return CustomFormListSerializer
        if self.action in ("create", "update", "partial_update"):
            return CustomFormWriteSerializer
        return CustomFormDetailSerializer


class FormCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'formcategory')
    pagination_class = CorePagination
    queryset = FormCategory.objects.all().order_by("Category")
    serializer_class = FormCategorySerializer
    search_fields = ["Category"]
    ordering_fields = ["id", "Category"]
    ordering = ["Category"]


class FormSubCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'formsubcategory')
    pagination_class = CorePagination
    queryset = FormSubCategory.objects.all().select_related("Category").order_by("SubCategory")
    serializer_class = FormSubCategorySerializer
    search_fields = ["SubCategory", "Category__Category"]
    ordering_fields = ["id", "SubCategory", "Category"]
    ordering = ["SubCategory"]
