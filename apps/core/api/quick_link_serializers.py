from rest_framework import serializers

from apps.core.models import QuickLink


class QuickLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuickLink
        fields = ["id", "Name", "Action", "URL", "Icon", "ExpireAt"]

    def validate_Name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Name is required.")
        if len(value) > 100:
            raise serializers.ValidationError("Name must be 100 characters or less.")
        return value

    def validate_Action(self, value):
        if value and len(value) > 100:
            raise serializers.ValidationError("Action must be 100 characters or less.")
        return value

    def validate_URL(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("URL is required.")
        return value
