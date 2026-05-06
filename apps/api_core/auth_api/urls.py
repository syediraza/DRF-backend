from django.urls import path

from .impersonation_views import ImpersonateStartView, ImpersonateStopView
from .views import LoginView, LogoutView, MeView, RefreshView, VerifyView


app_name = "auth_api"

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("refresh/", RefreshView.as_view(), name="refresh"),
    path("verify/", VerifyView.as_view(), name="verify"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("me/", MeView.as_view(), name="me"),
    path("impersonate/", ImpersonateStartView.as_view(), name="impersonate"),
    path("impersonate/stop/", ImpersonateStopView.as_view(), name="impersonate-stop"),
]
