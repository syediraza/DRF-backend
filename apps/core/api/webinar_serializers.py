from rest_framework import serializers

from apps.core.models import Webinar


class WebinarListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Webinar
        fields = [
            "id",
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
        ]


class WebinarDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Webinar
        fields = [
            "id",
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
        ]


class WebinarWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Webinar
        fields = [
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
        ]
