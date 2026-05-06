from django.urls import path

from .notes_views import CompanyNotesViewSet

notes_list = CompanyNotesViewSet.as_view({"get": "list", "post": "create"})
notes_detail = CompanyNotesViewSet.as_view(
    {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("<int:company_pk>/notes/", notes_list, name="company-notes-list"),
    path("<int:company_pk>/notes/<int:pk>/", notes_detail, name="company-notes-detail"),
]
