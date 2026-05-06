from rest_framework import serializers

from apps.client.models import Client
from apps.broker.models import (
    AccountStructureItem,
    AccountValue,
    Address,
    AgencyDefinedCategoryItems,
    AgencyDefinedCodeItem,
    AccountingValue,
    AllStructuresSelectedOption,
    BillingValue,
    Broker,
    BrokerAgencyCode,
    BrokerInformation,
    BrokerNotes,
    CategoriesHistoryValue,
    ComplianceIdentificationNumbersValue,
    IdentificationNumberItem,
    IdentificationNumberItems,
    InternalAgencyExternalBrokerOption,
    RelationshipItem,
    RelationshipItems,
    StatusOption,
    StructureItems,
)
from apps.client.api.serializers import (
    BORSubmissionSlimSerializer,
    CLSubmissionSlimSerializer,
    ClientSlimSerializer,
    DocumentRequestSlimSerializer,
    MarketedPolicySlimSerializer,
    PolicyActivitySlimSerializer,
    PolicySlimSerializer,
)


class AccountStructureItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountStructureItem
        fields = ["id", "AgencyCode", "BranchCode", "DepartmentCode", "ProfitCenterCode", "Flag"]


class StructureItemsSerializer(serializers.ModelSerializer):
    account_structure_items = AccountStructureItemSerializer(
        source="accountstructureitem_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = StructureItems
        fields = ["id", "account_structure_items"]


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            "id",
            "Street1",
            "Street2",
            "Street3",
            "City",
            "County",
            "StateOrProvinceCode",
            "CountryCode",
            "ZipOrPostalCode",
        ]


class AllStructuresSelectedOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllStructuresSelectedOption
        fields = ["id", "OptionName", "Value"]


class BrokerAccountValueSerializer(serializers.ModelSerializer):
    addresses = AddressSerializer(source="address_set", many=True, read_only=True)
    structure_items = StructureItemsSerializer(source="structureitems_set", many=True, read_only=True)
    structure_options = AllStructuresSelectedOptionSerializer(
        source="allstructuresselectedoption_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = AccountValue
        fields = [
            "id",
            "AddressDescription",
            "Comments",
            "FaxCountryCode",
            "FaxDescription",
            "FaxExtension",
            "FaxNumber",
            "PhoneCountryCode",
            "PhoneDescription",
            "PhoneExtension",
            "PhoneNumber",
            "Website",
            "SiteID",
            "addresses",
            "structure_items",
            "structure_options",
        ]


class InternalAgencyExternalBrokerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InternalAgencyExternalBrokerOption
        fields = ["id", "OptionName", "Value"]


class AccountingValueSerializer(serializers.ModelSerializer):
    options = InternalAgencyExternalBrokerOptionSerializer(
        source="internalagencyexternalbrokeroption_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = AccountingValue
        fields = [
            "id",
            "AutomaticallyPostToGeneralLedger",
            "BatchPaymentMethod",
            "BillBrokerNet",
            "CommissionPayable",
            "GeneralLedgerSubAccount",
            "InternalAgencyCode",
            "PremiumPayable",
            "Receivable",
            "Receives1099Form",
            "options",
        ]


class BillingValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillingValue
        fields = [
            "id",
            "AllowOnNewBusiness",
            "AllowOnRenewalBusiness",
            "ApplyLateChargesOnOverdueBalances",
            "IncludeCommissionsDue",
            "IncludeRetainedCommission",
            "InvoiceLayout",
            "InvoicePageBreak",
            "StatementLayout",
            "StatementPageBreak",
            "CountryOfOperationCode",
        ]


class RelationshipItemSerializer(serializers.ModelSerializer):
    related_account_label = serializers.SerializerMethodField()

    class Meta:
        model = RelationshipItem
        fields = [
            "id",
            "Flag",
            "IfRelatedAccountTypeIsClientIsProspect",
            "RelatedAccountLookupCode",
            "RelatedAccountType",
            "RelationshipID",
            "RelationshipRole",
            "RelationshipType",
            "related_account_label",
        ]

    def get_related_account_label(self, obj):
        code = obj.RelatedAccountLookupCode
        if not code:
            return None
        ctype = (obj.RelatedAccountType or "").upper()
        if ctype == "CUST":
            name = Client.objects.filter(ClientLookupCode=code).values_list("AccountName", flat=True).first()
            return name
        if ctype == "BROK":
            name = Broker.objects.filter(LookupCode=code).values_list("AccountName", flat=True).first()
            return name
        return None


class RelationshipItemsSerializer(serializers.ModelSerializer):
    relationship_items = RelationshipItemSerializer(source="relationshipitem_set", many=True, read_only=True)

    class Meta:
        model = RelationshipItems
        fields = ["id", "relationship_items"]


class AgencyDefinedCodeItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgencyDefinedCodeItem
        fields = ["id", "ADCCategory", "ADCOption", "Flag", "AppliesTo"]


class AgencyDefinedCategoryItemsSerializer(serializers.ModelSerializer):
    agency_defined_code_items = AgencyDefinedCodeItemSerializer(
        source="agencydefinedcodeitem_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = AgencyDefinedCategoryItems
        fields = ["id", "agency_defined_code_items"]


class CategoriesHistoryValueSerializer(serializers.ModelSerializer):
    relationship_groups = RelationshipItemsSerializer(source="relationshipitems_set", many=True, read_only=True)
    agency_defined_category_items = AgencyDefinedCategoryItemsSerializer(
        source="agencydefinedcategoryitems_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = CategoriesHistoryValue
        fields = [
            "id",
            "DateConverted",
            "PriorAccountID",
            "relationship_groups",
            "agency_defined_category_items",
        ]


class StatusOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusOption
        fields = ["id", "OptionName", "Value"]


class IdentificationNumberItemSerializer(serializers.ModelSerializer):
    status_options = StatusOptionSerializer(source="statusoption_set", many=True, read_only=True)

    class Meta:
        model = IdentificationNumberItem
        fields = [
            "id",
            "Country",
            "Description",
            "ExpirationDate",
            "Flag",
            "IdentificationNumber",
            "IdentificationNumberID",
            "Rating",
            "StateProvinceCode",
            "Type",
            "status_options",
        ]


class IdentificationNumberItemsSerializer(serializers.ModelSerializer):
    identification_number_items = IdentificationNumberItemSerializer(
        source="identificationnumberitem_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = IdentificationNumberItems
        fields = ["id", "identification_number_items"]


class ComplianceIdentificationNumbersValueSerializer(serializers.ModelSerializer):
    identification_groups = IdentificationNumberItemsSerializer(
        source="identificationnumberitems_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = ComplianceIdentificationNumbersValue
        fields = ["id", "ComplianceFATCA", "identification_groups"]


class BrokerInformationSerializer(serializers.ModelSerializer):
    class Meta:
        model = BrokerInformation
        fields = ["id", "LogoFileLocation", "AskKodiakID"]


class BrokerAgencyCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BrokerAgencyCode
        fields = ["id", "PLAgencyCode", "CLAgencyCode", "Flag", "Description", "Created", "LastUpdated"]


class BrokerNotesSerializer(serializers.ModelSerializer):
    class Meta:
        model = BrokerNotes
        fields = ["id", "Notes"]


class BrokerLookupSerializer(serializers.ModelSerializer):
    """Minimal broker projection for async-select dropdowns (id, name, code only)."""

    class Meta:
        model = Broker
        fields = ["id", "AccountName", "LookupCode"]


class BrokerListSerializer(serializers.ModelSerializer):
    client_count = serializers.IntegerField(read_only=True)
    policy_count = serializers.IntegerField(read_only=True)
    marketed_policy_count = serializers.IntegerField(read_only=True)
    cl_submission_count = serializers.SerializerMethodField()
    account_relationships = serializers.SerializerMethodField()

    class Meta:
        model = Broker
        fields = [
            "id",
            "AccountName",
            "BusinessName",
            "BrokerID",
            "LookupCode",
            "PrimaryContactEmail",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "ActivationStatus",
            "SyncStatus",
            "SyncTimestamp",
            "client_count",
            "policy_count",
            "marketed_policy_count",
            "cl_submission_count",
            "account_relationships",
        ]

    def get_cl_submission_count(self, obj):
        a = getattr(obj, "cl_submission_affiliate_count", 0) or 0
        b = getattr(obj, "cl_submission_client_count", 0) or 0
        return a + b

    def get_account_relationships(self, obj):
        relationship_items = []
        for chv in obj.categorieshistoryvalue_set.all():
            for rel_items in chv.relationshipitems_set.all():
                relationship_items.extend(rel_items.relationshipitem_set.all())

        client_codes = set()
        broker_codes = set()
        for item in relationship_items:
            code = item.RelatedAccountLookupCode
            if not code:
                continue
            t = (item.RelatedAccountType or "").upper()
            if t == "CUST":
                client_codes.add(code)
            elif t == "BROK":
                broker_codes.add(code)

        client_names = {
            c["ClientLookupCode"]: c["AccountName"]
            for c in Client.objects.filter(ClientLookupCode__in=client_codes).values("ClientLookupCode", "AccountName")
        }
        broker_names = {
            b["LookupCode"]: b["AccountName"]
            for b in Broker.objects.filter(LookupCode__in=broker_codes).values("LookupCode", "AccountName")
        }

        rows = []
        for item in relationship_items:
            label = None
            code = item.RelatedAccountLookupCode
            if code:
                t = (item.RelatedAccountType or "").upper()
                if t == "CUST":
                    label = client_names.get(code)
                elif t == "BROK":
                    label = broker_names.get(code)
            rows.append(
                {
                    "relationship_id": item.id,
                    "relationship_type": item.RelationshipType,
                    "relationship_role": item.RelationshipRole,
                    "related_account_type": item.RelatedAccountType,
                    "related_account_lookup_code": code,
                    "related_account_label": label,
                    "is_prospect_related": item.IfRelatedAccountTypeIsClientIsProspect,
                }
            )
        return {"relationships": rows}


class BrokerWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = [
            "AccountName",
            "ActivationReason",
            "ActivationStatus",
            "BrokerID",
            "BusinessName",
            "BusinessPrefix",
            "BusinessSuffix",
            "DoNotPurge",
            "LookupCode",
            "PrimaryContactEmail",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "PrimaryContactMiddle",
            "PrimaryContactPhoneCountryCode",
            "PrimaryContactPhoneExtension",
            "PrimaryContactPhoneNumber",
            "PrimaryContactPhoneType",
            "PrimaryContactPrefix",
            "PrimaryContactSuffix",
            "IsAgriculture",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
        ]


class BrokerDetailSerializer(serializers.ModelSerializer):
    account_values = BrokerAccountValueSerializer(source="accountvalue_set", many=True, read_only=True)
    accounting_values = AccountingValueSerializer(source="accountingvalue_set", many=True, read_only=True)
    billing_values = BillingValueSerializer(source="billingvalue_set", many=True, read_only=True)
    categories_history_values = CategoriesHistoryValueSerializer(
        source="categorieshistoryvalue_set",
        many=True,
        read_only=True,
    )
    compliance_identification_values = ComplianceIdentificationNumbersValueSerializer(
        source="complianceidentificationnumbersvalue_set",
        many=True,
        read_only=True,
    )
    broker_information = BrokerInformationSerializer(source="brokerinformation_set", many=True, read_only=True)
    agency_codes = BrokerAgencyCodeSerializer(many=True, read_only=True)
    broker_notes = BrokerNotesSerializer(many=True, read_only=True)
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = Broker
        fields = [
            "id",
            "AccountName",
            "ActivationReason",
            "ActivationStatus",
            "BrokerID",
            "BusinessName",
            "BusinessPrefix",
            "BusinessSuffix",
            "DoNotPurge",
            "LookupCode",
            "PrimaryContactEmail",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "PrimaryContactMiddle",
            "PrimaryContactPhoneCountryCode",
            "PrimaryContactPhoneExtension",
            "PrimaryContactPhoneNumber",
            "PrimaryContactPhoneType",
            "PrimaryContactPrefix",
            "PrimaryContactSuffix",
            "Timestamp",
            "BrokerGUID",
            "IsAgriculture",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
            "SyncStatus",
            "SyncTimestamp",
            "account_values",
            "accounting_values",
            "billing_values",
            "categories_history_values",
            "compliance_identification_values",
            "broker_information",
            "agency_codes",
            "broker_notes",
            "avatar_url",
        ]

    def get_avatar_url(self, obj):
        try:
            img = obj.avatar_profile.avatar
            if img and hasattr(img, "url"):
                request = self.context.get("request")
                if request:
                    return request.build_absolute_uri(img.url)
                return img.url
        except Exception:
            return None
        return None


class BrokerRelatedDataSerializer(serializers.Serializer):
    client_count = serializers.IntegerField()
    policy_count = serializers.IntegerField()
    marketed_policy_count = serializers.IntegerField()
    cl_submission_count = serializers.IntegerField()
    bor_submission_count = serializers.IntegerField()
    document_request_count = serializers.IntegerField()
    policy_activity_count = serializers.IntegerField()
    clients = ClientSlimSerializer(many=True)
    policies = PolicySlimSerializer(many=True)
    marketed_policies = MarketedPolicySlimSerializer(many=True)
    cl_submissions = CLSubmissionSlimSerializer(many=True)
    bor_submissions = BORSubmissionSlimSerializer(many=True)
    document_requests = DocumentRequestSlimSerializer(many=True)
    policy_activities = PolicyActivitySlimSerializer(many=True)
