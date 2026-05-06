from rest_framework import serializers

from apps.contact.models import BusinessIndividualOption, Contact


class ContactListSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    contact_type = serializers.SerializerMethodField()

    class Meta:
        model = Contact
        fields = [
            "id",
            "ContactID",
            "AccountType",
            "BusinessName",
            "FirstName",
            "LastName",
            "full_name",
            "contact_type",
            "Description",
            "Prefix",
            "MiddleName",
            "Suffix",
            "PrimaryContact",
            "MainBusinessContact",
            "Timestamp",
            "SyncStatus",
            "SyncTimestamp",
        ]

    def get_full_name(self, obj):
        parts = []
        if obj.FirstName:
            parts.append(obj.FirstName)
        if obj.MiddleName:
            parts.append(obj.MiddleName)
        if obj.LastName:
            parts.append(obj.LastName)
        return " ".join(parts) if parts else None

    def get_contact_type(self, obj):
        bio_name = getattr(obj, "contact_type", None)
        if bio_name is not None:
            return bio_name
        bio = obj.businessindividualoption_set.first()
        return bio.OptionName if bio else None


class ContactDetailSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Contact
        fields = [
            "id",
            "ContactID",
            "AccountType",
            "AccountID",
            "BusinessName",
            "FirstName",
            "LastName",
            "MiddleName",
            "full_name",
            "Prefix",
            "Suffix",
            "Description",
            "AddressDescription",
            "Comments",
            "FormalHeading",
            "InFormalHeading",
            "PersonGUID",
            "SiteID",
            "PrimaryContact",
            "MainBusinessContact",
            "MailingFlag",
            "BillingFlag",
            "AccountAddressFlag",
            "Timestamp",
            "SyncStatus",
            "SyncTimestamp",
            "SyncMessage",
        ]

    def get_full_name(self, obj):
        parts = []
        if obj.FirstName:
            parts.append(obj.FirstName)
        if obj.MiddleName:
            parts.append(obj.MiddleName)
        if obj.LastName:
            parts.append(obj.LastName)
        return " ".join(parts) if parts else None
