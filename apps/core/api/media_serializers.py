from rest_framework import serializers

from apps.core.models import Media, MediaCategory, MediaSubCategory


class MediaCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaCategory
        fields = ["id", "Name"]


class MediaSubCategoryListSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(source="MediaCategory_id", read_only=True)
    category_name = serializers.CharField(source="MediaCategory.Name", read_only=True)

    class Meta:
        model = MediaSubCategory
        fields = ["id", "Name", "category_id", "category_name"]


class MediaSubCategoryDetailSerializer(serializers.ModelSerializer):
    category = MediaCategorySerializer(source="MediaCategory", read_only=True)

    class Meta:
        model = MediaSubCategory
        fields = ["id", "Name", "category"]


class MediaSubCategoryWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaSubCategory
        fields = ["Name", "MediaCategory"]

    def to_internal_value(self, data):
        data = data.copy() if hasattr(data, "copy") else dict(data)
        if "MediaCategory" in data:
            data["MediaCategory_id"] = data.pop("MediaCategory")
        return super().to_internal_value(data)

    def to_representation(self, instance):
        return MediaSubCategoryDetailSerializer(instance).data


class MediaListSerializer(serializers.ModelSerializer):
    subcategory_name = serializers.CharField(source="MediaSubCategory.Name", read_only=True, allow_null=True)
    category_name = serializers.CharField(source="MediaSubCategory.MediaCategory.Name", read_only=True, allow_null=True)

    class Meta:
        model = Media
        fields = [
            "id",
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
            "subcategory_name",
            "category_name",
        ]


class MediaDetailSerializer(serializers.ModelSerializer):
    subcategory = MediaSubCategoryListSerializer(source="MediaSubCategory", read_only=True, allow_null=True)

    class Meta:
        model = Media
        fields = [
            "id",
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
            "subcategory",
        ]


class MediaWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = [
            "Name",
            "Description",
            "URL",
            "Active",
            "Order",
            "MediaSubCategory",
        ]
