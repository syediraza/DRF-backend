from rest_framework import serializers

from apps.core.models import Product, ProductCategory


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ["id", "name"]

    def validate_name(self, value):
        qs = ProductCategory.objects.filter(name__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A category with this name already exists.")
        return value


class ProductListSerializer(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    added_by_name = serializers.CharField(source="added_by.get_full_name", read_only=True, allow_null=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "is_published",
            "category_names",
            "added_by_name",
            "created_at",
            "updated_at",
        ]

    def get_category_names(self, obj):
        return [cat.name for cat in obj.categories.all()]


class ProductDetailSerializer(serializers.ModelSerializer):
    categories = ProductCategorySerializer(many=True, read_only=True)
    added_by_name = serializers.CharField(source="added_by.get_full_name", read_only=True, allow_null=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "html",
            "logo",
            "is_published",
            "categories",
            "added_by",
            "added_by_name",
            "created_at",
            "updated_at",
        ]


class ProductWriteSerializer(serializers.ModelSerializer):
    added_by = serializers.PrimaryKeyRelatedField(
        queryset=Product.added_by.field.remote_field.model.objects.all(),
        write_only=True, required=False, allow_null=True
    )
    categories = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    affiliates = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    affiliate_visibility = serializers.ChoiceField(
        choices=["all", "selected"], write_only=True, required=False, default="all"
    )

    class Meta:
        model = Product
        fields = [
            "title",
            "slug",
            "short_description",
            "html",
            "is_published",
            "added_by",
            "categories",
            "affiliates",
            "affiliate_visibility",
            "logo",
        ]
        extra_kwargs = {
            "slug": {"required": False, "allow_blank": True},
        }

    def create(self, validated_data):
        category_ids = validated_data.pop("categories", [])
        affiliate_ids = validated_data.pop("affiliates", [])
        affiliate_visibility = validated_data.pop("affiliate_visibility", "all")
        slug = validated_data.pop("slug", "")
        added_by = validated_data.pop("added_by", None) or self.context["request"].user
        logo = validated_data.pop("logo", None)

        product = Product(added_by=added_by, **validated_data)
        if slug:
            product.slug = slug
        if logo:
            product.logo = logo
        product.save()

        if category_ids:
            product.categories.set(category_ids)

        if affiliate_visibility == "selected" and affiliate_ids:
            product.Affiliates.set(affiliate_ids)
        else:
            product.Affiliates.clear()

        return product

    def update(self, instance, validated_data):
        category_ids = validated_data.pop("categories", None)
        affiliate_ids = validated_data.pop("affiliates", None)
        affiliate_visibility = validated_data.pop("affiliate_visibility", None)
        slug = validated_data.pop("slug", None)
        logo = validated_data.pop("logo", None)
        added_by = validated_data.pop("added_by", None)

        if slug is not None:
            instance.slug = slug
        if logo is not None:
            instance.logo = logo
        if added_by is not None:
            instance.added_by = added_by

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if category_ids is not None:
            instance.categories.set(category_ids)

        if affiliate_visibility == "selected" and affiliate_ids:
            instance.Affiliates.set(affiliate_ids)
        elif affiliate_visibility == "all":
            instance.Affiliates.clear()

        return instance
