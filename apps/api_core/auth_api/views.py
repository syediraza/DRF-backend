from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenVerifySerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from user_agents import parse

from apps.core.models import UserSession

from .serializers import ARCUserTokenObtainPairSerializer, LogoutSerializer


User = get_user_model()


class LoginView(TokenObtainPairView):
    serializer_class = ARCUserTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200 and request.user.is_authenticated:
            self._create_session(request)
        return response

    def _create_session(self, request):
        if not request.session.session_key:
            request.session.create()
        agent = parse(request.META.get('HTTP_USER_AGENT', ''))
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR', '')
        ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')
        UserSession.objects.update_or_create(
            user=request.user,
            session_key=request.session.session_key,
            defaults={
                'ip_address': ip,
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'device': agent.device.family or '',
                'browser': agent.browser.family or '',
                'platform': agent.os.family or '',
                'is_active': True,
                'logout_time': None,
                'last_activity': timezone.now(),
            }
        )


class RefreshView(TokenRefreshView):
    pass


class VerifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        try:
            serializer = TokenVerifySerializer(data=request.data)
            if serializer.is_valid():
                return Response({"success": True}, status=status.HTTP_200_OK)
        except TokenError:
            pass

        return Response(
            {"success": False, "errors": "Token is invalid or expired"},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        UserSession.objects.filter(
            user=request.user, is_active=True
        ).update(is_active=False, logout_time=timezone.now())
        return Response({"detail": "Logout successful."}, status=status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        data = self._user_data(request.user)
        # Surface impersonation state so the SPA can render the banner.
        impersonator = getattr(request, "impersonator", None)
        data["impersonating"] = bool(getattr(request, "is_impersonated", False))
        data["impersonator"] = (
            {"id": impersonator.id, "username": impersonator.username}
            if impersonator
            else None
        )
        return Response(data)

    def patch(self, request):
        user = request.user

        for field in ("first_name", "last_name", "email"):
            if field in request.data:
                setattr(user, field, request.data[field])

        if "avatar" in request.FILES:
            user.avatar = request.FILES["avatar"]

        user.save()
        return Response(self._user_data(user))

    @staticmethod
    def _user_data(user):
        avatar_url = None
        if user.avatar and hasattr(user.avatar, "url"):
            try:
                avatar_url = user.avatar.url
            except Exception:
                avatar_url = None
        # Effective RBAC codenames come from the SAME resolver that
        # HasFeaturePermission enforces with — no parallel logic — so the UI
        # can never believe it has a permission the backend would deny.
        from apps.access_control.services import get_user_permission_codenames

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "avatar_url": avatar_url,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
            "groups": list(user.groups.values_list("name", flat=True)),
            "permissions": sorted(get_user_permission_codenames(user)),
        }
