from rest_framework import serializers

from apps.core.models import CustomForm, FormCategory, FormSubCategory


class FormCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FormCategory
        fields = ["id", "Category"]


class FormSubCategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="Category.Category", read_only=True, allow_null=True)

    class Meta:
        model = FormSubCategory
        fields = ["id", "SubCategory", "Category", "category_name"]


class CustomFormListSerializer(serializers.ModelSerializer):
    form_sub_category_names = serializers.SerializerMethodField()

    class Meta:
        model = CustomForm
        fields = [
            "id",
            "Title",
            "Description",
            "Type",
            "TypeID",
            "URL",
            "form_sub_category_names",
        ]

    def get_form_sub_category_names(self, obj):
        return [sc.SubCategory for sc in obj.FormSubCategories.all()]


class CustomFormDetailSerializer(serializers.ModelSerializer):
    FormSubCategories = FormSubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = CustomForm
        fields = [
            "id",
            "Title",
            "Description",
            "Type",
            "TypeID",
            "URL",
            "FormSubCategories",
        ]


class CustomFormWriteSerializer(serializers.ModelSerializer):
    FormSubCategories = serializers.PrimaryKeyRelatedField(
        queryset=FormSubCategory.objects.all(),
        many=True,
        required=False,
        allow_empty=True,
    )

    class Meta:
        model = CustomForm
        fields = [
            "Title",
            "Description",
            "Type",
            "TypeID",
            "URL",
            "FormSubCategories",
        ]

    def create(self, validated_data):
        sub_category_ids = validated_data.pop("FormSubCategories", [])
        instance = CustomForm.objects.create(**validated_data)
        if sub_category_ids:
            instance.FormSubCategories.set(sub_category_ids)
        return instance

    def update(self, instance, validated_data):
        sub_category_ids = validated_data.pop("FormSubCategories", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if sub_category_ids is not None:
            instance.FormSubCategories.set(sub_category_ids)
        return instance
