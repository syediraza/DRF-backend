from rest_framework import viewsets

from apps.core.models import QuickLink

from .pagination import CorePagination
from apps.access_control.rest_permissions import HasFeaturePermission
from .quick_link_serializers import QuickLinkSerializer


class QuickLinkViewSet(viewsets.ModelViewSet):
    permission_classes = [HasFeaturePermission]
    access_resource = ('core', 'quicklink')
    pagination_class = CorePagination
    queryset = QuickLink.objects.all()
    serializer_class = QuickLinkSerializer
    search_fields = ["Name", "URL"]
    ordering_fields = ["id", "Name", "Action", "URL", "Icon"]
    ordering = ["Name"]
