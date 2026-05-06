from rest_framework import serializers

from apps.core.models import ServiceChargeCategory, ServiceChargeDefinition


class ServiceChargeCategorySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceChargeCategory
        fields = ["id", "category"]


class ServiceChargeDefinitionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(
        source="category.category",
        read_only=True,
    )

    class Meta:
        model = ServiceChargeDefinition
        fields = [
            "id",
            "category",
            "category_name",
            "type",
            "subtype",
            "cost",
        ]

    def validate_type(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Type is required.")
        if len(value) > 120:
            raise serializers.ValidationError("Type must be 120 characters or less.")
        return value

    def validate_subtype(self, value):
        if value and len(value) > 120:
            raise serializers.ValidationError("Subtype must be 120 characters or less.")
        return value

    def validate_cost(self, value):
        if value <= 0:
            raise serializers.ValidationError("Cost must be greater than zero.")
        return value

    def validate_category(self, value):
        if not value:
            raise serializers.ValidationError("Category is required.")
        return value

