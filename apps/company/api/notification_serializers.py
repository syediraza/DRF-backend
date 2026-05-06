from rest_framework import serializers

from apps.broker.models import Broker
from apps.company.models import (
    CompanyNotification,
    NotificationCategory,
    NotificationSection,
    NotificationTag,
    UserNotificationHistory,
)


class NotificationCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationCategory
        fields = ["id", "Category"]


class NotificationTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTag
        fields = ["id", "Tag"]


class NotificationSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationSection
        fields = ["id", "Section", "Description"]


class NotificationListSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="Title")
    company_id = serializers.IntegerField(source="Company.id", read_only=True, allow_null=True)
    company_name = serializers.CharField(source="Company.AccountName", read_only=True, allow_null=True)
    broker_id = serializers.IntegerField(source="Broker.id", read_only=True, allow_null=True)
    broker_name = serializers.CharField(source="Broker.AccountName", read_only=True, allow_null=True)
    section_id = serializers.IntegerField(source="Section.id", read_only=True, allow_null=True)
    section_name = serializers.CharField(source="Section.Section", read_only=True, allow_null=True)
    category_names = serializers.SerializerMethodField()
    tag_names = serializers.SerializerMethodField()
    is_read = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(source="Created", read_only=True)
    updated_at = serializers.DateTimeField(source="LastUpdated", read_only=True)
    event_start = serializers.DateTimeField(source="EventStartDateTime", read_only=True, allow_null=True)
    event_end = serializers.DateTimeField(source="EventEndDateTime", read_only=True, allow_null=True)
    scheduled_publish = serializers.DateTimeField(source="ScheduledPublish", read_only=True, allow_null=True)
    expire_at = serializers.DateTimeField(source="ExpireAt", read_only=True, allow_null=True)
    recurrence = serializers.CharField(source="Recurrence")
    recurrence_end = serializers.DateTimeField(source="RecurrenceEndDate", read_only=True, allow_null=True)

    class Meta:
        model = CompanyNotification
        fields = [
            "id",
            "company_id",
            "company_name",
            "broker_id",
            "broker_name",
            "title",
            "section_id",
            "section_name",
            "category_names",
            "tag_names",
            "state",
            "event_start",
            "event_end",
            "scheduled_publish",
            "expire_at",
            "recurrence",
            "recurrence_end",
            "is_read",
            "is_active",
            "created_at",
            "updated_at",
        ]

    def get_category_names(self, obj):
        return [c.Category for c in obj.Categories.all()]

    def get_tag_names(self, obj):
        return [t.Tag for t in obj.Tags.all()]

    def get_is_read(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return UserNotificationHistory.objects.filter(
                User=request.user, Notification=obj, IsRead=True
            ).exists()
        return False

    def get_is_active(self, obj):
        return obj.is_visible()


class NotificationDetailSerializer(serializers.ModelSerializer):
    company_id = serializers.IntegerField(source="Company.id", read_only=True, allow_null=True)
    company_name = serializers.CharField(source="Company.AccountName", read_only=True, allow_null=True)
    broker_id = serializers.IntegerField(source="Broker.id", read_only=True, allow_null=True)
    broker_name = serializers.CharField(source="Broker.AccountName", read_only=True, allow_null=True)
    section_id = serializers.IntegerField(source="Section.id", read_only=True, allow_null=True)
    section_name = serializers.CharField(source="Section.Section", read_only=True, allow_null=True)
    categories = NotificationCategorySerializer(source="Categories", many=True, read_only=True)
    tags = NotificationTagSerializer(source="Tags", many=True, read_only=True)
    is_read = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(source="Created", read_only=True)
    updated_at = serializers.DateTimeField(source="LastUpdated", read_only=True)
    event_start = serializers.DateTimeField(source="EventStartDateTime", read_only=True, allow_null=True)
    event_end = serializers.DateTimeField(source="EventEndDateTime", read_only=True, allow_null=True)
    scheduled_publish = serializers.DateTimeField(source="ScheduledPublish", read_only=True, allow_null=True)
    expire_at = serializers.DateTimeField(source="ExpireAt", read_only=True, allow_null=True)
    recurrence = serializers.CharField(source="Recurrence")
    recurrence_end = serializers.DateTimeField(source="RecurrenceEndDate", read_only=True, allow_null=True)
    read_at = serializers.SerializerMethodField()
    last_updated_by_id = serializers.IntegerField(source="LastUpdatedBy.id", read_only=True, allow_null=True)

    class Meta:
        model = CompanyNotification
        fields = [
            "id",
            "company_id",
            "company_name",
            "broker_id",
            "broker_name",
            "title",
            "body",
            "section_id",
            "section_name",
            "categories",
            "tags",
            "state",
            "event_start",
            "event_end",
            "scheduled_publish",
            "expire_at",
            "recurrence",
            "recurrence_end",
            "is_read",
            "is_active",
            "last_updated_by_id",
            "created_at",
            "updated_at",
            "read_at",
        ]

    def get_is_read(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return UserNotificationHistory.objects.filter(
                User=request.user, Notification=obj, IsRead=True
            ).exists()
        return False

    def get_is_active(self, obj):
        return obj.is_visible()

    def get_read_at(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            history = UserNotificationHistory.objects.filter(
                User=request.user, Notification=obj
            ).first()
            if history and history.ReadAt:
                return history.ReadAt
        return None

    title = serializers.CharField(source="Title")
    body = serializers.CharField(source="Body")
    state = serializers.CharField(allow_null=True)
    recurrence = serializers.CharField(source="Recurrence")


class NotificationWriteSerializer(serializers.ModelSerializer):
    title = serializers.CharField()
    body = serializers.CharField(required=False, allow_blank=True)
    company_id = serializers.IntegerField(allow_null=True, required=False)
    broker_id = serializers.IntegerField(allow_null=True, required=False)
    section_id = serializers.IntegerField(allow_null=True, required=False)
    category_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    tag_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    is_read = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    state = serializers.CharField(allow_null=True, required=False)
    recurrence = serializers.CharField(required=False)
    event_start = serializers.DateTimeField(allow_null=True, required=False)
    event_end = serializers.DateTimeField(allow_null=True, required=False)
    scheduled_publish = serializers.DateTimeField(allow_null=True, required=False)
    expire_at = serializers.DateTimeField(allow_null=True, required=False)
    recurrence_end = serializers.DateTimeField(allow_null=True, required=False)

    class Meta:
        model = CompanyNotification
        fields = [
            "company_id",
            "broker_id",
            "title",
            "body",
            "section_id",
            "category_ids",
            "tag_ids",
            "state",
            "event_start",
            "event_end",
            "scheduled_publish",
            "expire_at",
            "recurrence",
            "recurrence_end",
            "is_read",
            "is_active",
        ]

    def to_representation(self, instance):
        return NotificationDetailSerializer(instance, context=self.context).data

    def validate_company_id(self, value):
        if value is None:
            return value
        from apps.company.models import Company
        if not Company.objects.filter(id=value).exists():
            raise serializers.ValidationError("Company not found.")
        return value

    def validate_broker_id(self, value):
        if value is None:
            return value
        if not Broker.objects.filter(id=value).exists():
            raise serializers.ValidationError("Broker not found.")
        return value

    def validate_section_id(self, value):
        if value is None:
            return value
        if not NotificationSection.objects.filter(id=value).exists():
            raise serializers.ValidationError("Section not found.")
        return value

    def create(self, validated_data):
        category_ids = validated_data.pop("category_ids", [])
        tag_ids = validated_data.pop("tag_ids", [])
        company_id = validated_data.pop("company_id", None)
        broker_id = validated_data.pop("broker_id", None)
        section_id = validated_data.pop("section_id", None)

        data = {}
        if company_id is not None:
            data["Company_id"] = company_id
        if broker_id is not None:
            data["Broker_id"] = broker_id
        if section_id is not None:
            data["Section_id"] = section_id

        field_map = {
            "title": "Title",
            "body": "Body",
            "state": "state",
            "event_start": "EventStartDateTime",
            "event_end": "EventEndDateTime",
            "scheduled_publish": "ScheduledPublish",
            "expire_at": "ExpireAt",
            "recurrence": "Recurrence",
            "recurrence_end": "RecurrenceEndDate",
        }
        for snake, pascal in field_map.items():
            if snake in validated_data:
                data[pascal] = validated_data[snake]

        request = self.context.get("request")
        if request and request.user.is_authenticated:
            data["LastUpdatedBy"] = request.user

        notification = CompanyNotification.objects.create(**data)

        if category_ids:
            notification.Categories.set(
                NotificationCategory.objects.filter(id__in=category_ids)
            )
        if tag_ids:
            notification.Tags.set(
                NotificationTag.objects.filter(id__in=tag_ids)
            )
        return notification

    def update(self, instance, validated_data):
        category_ids = validated_data.pop("category_ids", None)
        tag_ids = validated_data.pop("tag_ids", None)
        company_id = validated_data.pop("company_id", None)
        broker_id = validated_data.pop("broker_id", None)
        section_id = validated_data.pop("section_id", None)

        if company_id is not None:
            instance.Company_id = company_id
        if broker_id is not None:
            instance.Broker_id = broker_id
        if section_id is not None:
            instance.Section_id = section_id

        field_map = {
            "title": "Title",
            "body": "Body",
            "state": "state",
            "event_start": "EventStartDateTime",
            "event_end": "EventEndDateTime",
            "scheduled_publish": "ScheduledPublish",
            "expire_at": "ExpireAt",
            "recurrence": "Recurrence",
            "recurrence_end": "RecurrenceEndDate",
        }
        for snake, pascal in field_map.items():
            if snake in validated_data:
                setattr(instance, pascal, validated_data[snake])

        request = self.context.get("request")
        if request and request.user.is_authenticated:
            instance.LastUpdatedBy = request.user

        instance.save()

        if category_ids is not None:
            instance.Categories.set(
                NotificationCategory.objects.filter(id__in=category_ids)
            )
        if tag_ids is not None:
            instance.Tags.set(
                NotificationTag.objects.filter(id__in=tag_ids)
            )
        return instance
