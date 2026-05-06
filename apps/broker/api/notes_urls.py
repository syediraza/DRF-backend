from django.urls import path

from .notes_views import BrokerNotesViewSet

notes_list = BrokerNotesViewSet.as_view({"get": "list", "post": "create"})
notes_detail = BrokerNotesViewSet.as_view(
    {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("<int:broker_pk>/notes/", notes_list, name="broker-notes-list"),
    path("<int:broker_pk>/notes/<int:pk>/", notes_detail, name="broker-notes-detail"),
]
