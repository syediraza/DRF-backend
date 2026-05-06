from rest_framework import serializers

from apps.core.models import UserSession


class UserSessionListSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserSession
        fields = [
            "id", "username", "user_email", "ip_address",
            "device", "browser", "platform",
            "login_time", "last_activity", "logout_time", "is_active",
        ]


class UserSessionDetailSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserSession
        fields = [
            "id", "username", "user_email", "session_key",
            "ip_address", "user_agent", "device", "browser", "platform",
            "login_time", "last_activity", "logout_time", "is_active",
        ]
