from rest_framework import serializers

from apps.core.models import ChangelogVersion, ChangelogItem


class ChangelogItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChangelogItem
        fields = ["id", "version", "category", "description", "order"]
        read_only_fields = ["version"]


class ChangelogVersionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChangelogVersion
        fields = ["id", "version", "release_date", "published", "audience"]


class ChangelogVersionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChangelogVersion
        fields = ["id", "version", "release_date", "published", "audience"]
        read_only_fields = ["id"]


class ChangelogVersionDetailSerializer(serializers.ModelSerializer):
    items = ChangelogItemSerializer(many=True, read_only=True)

    class Meta:
        model = ChangelogVersion
        fields = ["id", "version", "release_date", "published", "audience", "items"]
