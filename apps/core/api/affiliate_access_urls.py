from django.urls import path

from .affiliate_access_views import (
    AffiliateAccessGroupDetailView,
    AffiliateAccessGroupFeatureView,
    AffiliateAccessGroupsView,
    AffiliateAccessMatrixView,
)

urlpatterns = [
    path('matrix/', AffiliateAccessMatrixView.as_view(), name='affiliate-access-matrix'),
    path('groups/', AffiliateAccessGroupsView.as_view(), name='affiliate-access-groups'),
    path('groups/<int:group_id>/', AffiliateAccessGroupDetailView.as_view(),
         name='affiliate-access-group-detail'),
    path('groups/<int:group_id>/features/', AffiliateAccessGroupFeatureView.as_view(),
         name='affiliate-access-group-feature'),
]
