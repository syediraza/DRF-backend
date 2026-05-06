from rest_framework import serializers

from apps.core.models import UserActionLog


class AuditLogListSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserActionLog
        fields = [
            "id", "username", "user_email", "action", "description",
            "path", "method", "status_code", "entity_type", "entity_id",
            "ip_address", "referrer", "timestamp",
        ]


class AuditLogDetailSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    session_id = serializers.IntegerField(source="session.id", read_only=True, allow_null=True)

    class Meta:
        model = UserActionLog
        fields = [
            "id", "username", "user_email", "session_id",
            "action", "description", "path", "method", "status_code",
            "url_name", "query_string", "ip_address", "referrer",
            "entity_type", "entity_id", "timestamp",
        ]
