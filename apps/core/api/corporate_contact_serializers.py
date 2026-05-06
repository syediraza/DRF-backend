from rest_framework import serializers

from apps.core.models import CorporateContact, ContactCategories, ContactType


class ContactCategorySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactCategories
        fields = ["id", "Category", "Description"]


class ContactTypeSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactType
        fields = ["id", "name"]


class CorporateContactListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="Category.Category", read_only=True, allow_null=True)
    category_id = serializers.IntegerField(source="Category.id", read_only=True, allow_null=True)
    types_list = serializers.SerializerMethodField()

    class Meta:
        model = CorporateContact
        fields = [
            "id",
            "Name",
            "EmailAddress",
            "Title",
            "PhoneNumber",
            "Description",
            "category_name",
            "category_id",
            "types_list",
        ]

    def get_types_list(self, obj):
        return [{"id": t.id, "name": t.name} for t in obj.Types.all()]


class CorporateContactDetailSerializer(serializers.ModelSerializer):
    category = ContactCategorySlimSerializer(source="Category", read_only=True, allow_null=True)
    types = ContactTypeSlimSerializer(many=True, read_only=True)

    class Meta:
        model = CorporateContact
        fields = [
            "id",
            "Name",
            "EmailAddress",
            "Title",
            "PhoneNumber",
            "Description",
            "category",
            "types",
            "Headshot",
        ]


class CorporateContactWriteSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(required=False, allow_null=True)
    type_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    class Meta:
        model = CorporateContact
        fields = [
            "Name",
            "EmailAddress",
            "Title",
            "PhoneNumber",
            "Description",
            "category_id",
            "type_ids",
            "Headshot",
        ]

    def validate_category_id(self, value):
        if value is not None:
            from apps.core.models import ContactCategories
            if not ContactCategories.objects.filter(id=value).exists():
                raise serializers.ValidationError("Invalid category ID.")
        return value

    def validate_type_ids(self, value):
        if value:
            from apps.core.models import ContactType
            existing = set(ContactType.objects.filter(id__in=value).values_list("id", flat=True))
            missing = set(value) - existing
            if missing:
                raise serializers.ValidationError(f"Invalid type IDs: {sorted(missing)}")
        return value

    def create(self, validated_data):
        type_ids = validated_data.pop("type_ids", [])
        category_id = validated_data.pop("category_id", None)
        if category_id is not None:
            validated_data["Category_id"] = category_id
        instance = CorporateContact.objects.create(**validated_data)
        if type_ids:
            instance.Types.set(type_ids)
        return instance

    def update(self, instance, validated_data):
        type_ids = validated_data.pop("type_ids", None)
        category_id = validated_data.pop("category_id", None)
        if category_id is not None:
            instance.Category_id = category_id
        elif "category_id" in self.initial_data and category_id is None:
            instance.Category_id = None
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if type_ids is not None:
            instance.Types.set(type_ids)
        return instance
