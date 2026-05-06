from rest_framework import serializers

from apps.broker.models import Broker
from apps.client.models import (
    AccountValue,
    Address,
    AgencyDefinedCategories,
    AgencyDefinedCodeItem,
    AgencyStructureItem,
    AllStructuresSelectedOption,
    BillingModeOption,
    BillingValue,
    CategoriesHistoryValue,
    Client,
    ConfidentialClientAccessAllSelectedOption,
    ConfidentialClientAccessValue,
    EmployeeBenefitsValue,
    FormatOption,
    InActivateOption,
    RelationshipItem,
    Relationships,
    ServicingContacts,
    ServicingRoleItem,
    Structure,
)
from apps.policy.models import Policy, BORSubmission, DocumentRequest
from apps.marketedpolicy.models import CLSubmission, MarketedPolicy
from apps.activity.models import PolicyActivity


class BrokerSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = ["id", "AccountName", "LookupCode", "BrokerID"]


class AgencyStructureItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgencyStructureItem
        fields = ["id", "AgencyCode", "BranchCode", "DepartmentCode", "ProfitCenterCode", "Flag"]


class AllStructuresSelectedOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllStructuresSelectedOption
        fields = ["id", "OptionName", "Value"]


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


class StructureSerializer(serializers.ModelSerializer):
    agency_structure_items = AgencyStructureItemSerializer(source="agencystructureitem_set", many=True, read_only=True)

    class Meta:
        model = Structure
        fields = ["id", "agency_structure_items"]


class AccountValueSerializer(serializers.ModelSerializer):
    addresses = AddressSerializer(source="address_set", many=True, read_only=True)
    structures = StructureSerializer(source="structure_set", many=True, read_only=True)
    structure_options = AllStructuresSelectedOptionSerializer(source="allstructuresselectedoption_set", many=True, read_only=True)

    class Meta:
        model = AccountValue
        fields = [
            "id",
            "AddressDescription",
            "BusinessDepartment",
            "BusinessJobTitle",
            "Comments",
            "EmailAddress",
            "EmailAddress2",
            "AccountEmail",
            "AccountEmailDescription",
            "Extension",
            "PhoneCountryCode",
            "NumberDescription",
            "NumberType",
            "Number",
            "NumberCallPermission",
            "FaxCountryCode",
            "FaxDescription",
            "FaxExtension",
            "FaxNumber",
            "MobileCountryCode",
            "MobileDescription",
            "MobileExtension",
            "MobileNumber",
            "ResidenceCountryCode",
            "ResidenceDescription",
            "ResidenceExtension",
            "ResidenceNumber",
            "BusinessCountryCode",
            "BusinessDescription",
            "BusinessExtension",
            "BusinessNumber",
            "Website",
            "WebsiteDescription",
            "SiteID",
            "addresses",
            "structures",
            "structure_options",
        ]


class BillingModeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillingModeOption
        fields = ["id", "OptionName", "Value"]


class BillingValueSerializer(serializers.ModelSerializer):
    billing_mode_options = BillingModeOptionSerializer(source="billingmodeoption_set", many=True, read_only=True)

    class Meta:
        model = BillingValue
        fields = [
            "id",
            "BrokerLookupCode",
            "ServiceChargeFlag",
            "InvoiceLayout",
            "InvoicePageBreak",
            "StatementLayout",
            "StatementPageBreak",
            "BillBrokerNet",
            "CPAAuthorized",
            "AllowOnNewBusiness",
            "AllowOnRenewalBusiness",
            "GeneralLedgerSubAccount",
            "BatchPaymentMethod",
            "BillingCompanyID",
            "CompanyStateCodeItemsValue",
            "IsBillingCompany",
            "IsIssuingCompany",
            "IsParentCompany",
            "IssuesBinders",
            "ParentCompanyID",
            "ReconciliationMethod",
            "billing_mode_options",
        ]


class ServicingRoleItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicingRoleItem
        fields = ["id", "Description", "EmployeeLookupCode", "Role", "Code"]


class ServicingContactsSerializer(serializers.ModelSerializer):
    servicing_role_items = ServicingRoleItemSerializer(source="servicingroleitem_set", many=True, read_only=True)

    class Meta:
        model = ServicingContacts
        fields = ["id", "servicing_role_items"]


class RelationshipItemSerializer(serializers.ModelSerializer):
    related_broker_name = serializers.SerializerMethodField()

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
            "related_broker_name",
        ]

    def get_related_broker_name(self, obj):
        if not obj.RelatedAccountLookupCode:
            return None

        broker_lookup = self.context.get("broker_lookup", {})
        return broker_lookup.get(obj.RelatedAccountLookupCode)


class RelationshipsSerializer(serializers.ModelSerializer):
    relationship_items = serializers.SerializerMethodField()

    class Meta:
        model = Relationships
        fields = ["id", "relationship_items"]

    def get_relationship_items(self, obj):
        serializer = RelationshipItemSerializer(
            obj.relationshipitem_set.all(),
            many=True,
            context=self.context,
        )
        return serializer.data


class AgencyDefinedCodeItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgencyDefinedCodeItem
        fields = ["id", "ADCCategory", "ADCOption", "Flag", "AppliesTo"]


class AgencyDefinedCategoriesSerializer(serializers.ModelSerializer):
    agency_defined_code_items = AgencyDefinedCodeItemSerializer(source="agencydefinedcodeitem_set", many=True, read_only=True)

    class Meta:
        model = AgencyDefinedCategories
        fields = ["id", "agency_defined_code_items"]


class CategoriesHistoryValueSerializer(serializers.ModelSerializer):
    relationships = serializers.SerializerMethodField()
    agency_defined_categories = AgencyDefinedCategoriesSerializer(source="agencydefinedcategories_set", many=True, read_only=True)

    class Meta:
        model = CategoriesHistoryValue
        fields = [
            "id",
            "DateConverted",
            "PriorAccountID",
            "UpdatedBy",
            "UpdatedDate",
            "relationships",
            "agency_defined_categories",
        ]

    def get_relationships(self, obj):
        serializer = RelationshipsSerializer(
            obj.relationships_set.all(),
            many=True,
            context=self.context,
        )
        return serializer.data


class ConfidentialClientAccessAllSelectedOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfidentialClientAccessAllSelectedOption
        fields = ["id", "OptionName", "Value"]


class ConfidentialClientAccessValueSerializer(serializers.ModelSerializer):
    options = ConfidentialClientAccessAllSelectedOptionSerializer(
        source="confidentialclientaccessallselectedoption_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = ConfidentialClientAccessValue
        fields = ["id", "options"]


class EmployeeBenefitsValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeBenefitsValue
        fields = [
            "id",
            "CobraAdministration",
            "ERISAEffectiveDate",
            "ERISAExpirationDate",
            "Form5500Required",
            "FullTimeEquivalent",
            "FullTimeEquivalentAsOf",
            "HIPAASelected",
            "HIPAASignedDate",
            "NumberEligible",
            "NumberEligibleAsOf",
            "NumberOfEmployees",
            "NumberOfEmployeesAsOf",
            "NumberOfRetirees",
            "NumberOfRetireesAsOf",
            "VerifiedDate",
            "WrapDocument",
        ]


class FormatOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormatOption
        fields = ["id", "OptionName", "Value"]


class InActivateOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InActivateOption
        fields = ["id", "OptionName", "Value"]


class ClientListSerializer(serializers.ModelSerializer):
    policy_count = serializers.IntegerField(read_only=True)
    broker_name = serializers.CharField(read_only=True)

    class Meta:
        model = Client
        fields = [
            "id",
            "AccountName",
            "ClientLookupCode",
            "IsProspectFlag",
            "SyncStatus",
            "broker_name",
            "policy_count",
        ]


class ClientWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = [
            "AccountName",
            "AdditionalContactFirst",
            "AdditionalContactLast",
            "AdditionalContactMiddle",
            "AdditionalContactPrefix",
            "AdditionalContactSuffix",
            "BusinessName",
            "ClientID",
            "ClientLookupCode",
            "InActivateReason",
            "IsAgriculture",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
            "IsProspectFlag",
            "NAICS",
            "NAICSDescription",
            "PrimaryContactCountryCode",
            "PrimaryContactCallPermission",
            "PrimaryContactEmail",
            "PrimaryContactExtension",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "PrimaryContactMiddle",
            "PrimaryContactNumber",
            "PrimaryContactNumberType",
            "PrimaryContactPrefix",
            "PrimaryContactSuffix",
            "broker",
            "epic_broker_id",
            "DoNotPurge",
        ]


class ClientDetailSerializer(serializers.ModelSerializer):
    broker = BrokerSlimSerializer(read_only=True)
    account_values = AccountValueSerializer(source="accountvalue_set", many=True, read_only=True)
    billing_values = BillingValueSerializer(source="billingvalue_set", many=True, read_only=True)
    servicing_contacts = ServicingContactsSerializer(source="servicingcontacts_set", many=True, read_only=True)
    categories_history_values = serializers.SerializerMethodField()
    confidential_client_access_values = ConfidentialClientAccessValueSerializer(
        source="confidentialclientaccessvalue_set",
        many=True,
        read_only=True,
    )
    policy_count = serializers.IntegerField(read_only=True)
    marketed_policy_count = serializers.IntegerField(read_only=True)
    cl_submission_count = serializers.IntegerField(read_only=True)
    employee_benefits = EmployeeBenefitsValueSerializer(source="employeebenefitsvalue_set", many=True, read_only=True)
    format_options = FormatOptionSerializer(source="formatoption_set", many=True, read_only=True)
    inactivate_options = InActivateOptionSerializer(source="inactivateoption_set", many=True, read_only=True)

    class Meta:
        model = Client
        fields = [
            "id",
            "policy_count",
            "marketed_policy_count",
            "cl_submission_count",
            "AccountName",
            "AdditionalContactFirst",
            "AdditionalContactLast",
            "AdditionalContactMiddle",
            "AdditionalContactPrefix",
            "AdditionalContactSuffix",
            "BusinessName",
            "BusinessPrefix",
            "BusinessSuffix",
            "DUNS",
            "ClientID",
            "ClientLookupCode",
            "InActivateReason",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
            "IsProspectFlag",
            "PrimaryContactCallPermission",
            "PrimaryContactEmail",
            "PrimaryContactExtension",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "PrimaryContactMiddle",
            "PrimaryContactNumber",
            "PrimaryContactNumberType",
            "PrimaryContactPrefix",
            "PrimaryContactSuffix",
            "Timestamp",
            "IsAgriculture",
            "PrimaryContactCountryCode",
            "AccountSourceID",
            "ClientGUID",
            "DoNotPurge",
            "NAICS",
            "NAICSDescription",
            "SyncStatus",
            "SyncTimestamp",
            "SyncMessage",
            "CreatedBy",
            "CreatedOn",
            "broker",
            "epic_broker_id",
            "account_values",
            "billing_values",
            "servicing_contacts",
            "categories_history_values",
            "confidential_client_access_values",
            "employee_benefits",
            "format_options",
            "inactivate_options",
        ]

    def get_categories_history_values(self, obj):
        relationship_items = RelationshipItem.objects.filter(
            Relationships__CategoriesHistoryValue__Client=obj
        )
        lookup_codes = {
            item.RelatedAccountLookupCode
            for item in relationship_items
            if item.RelatedAccountLookupCode
        }
        broker_lookup = {
            b["LookupCode"]: b["AccountName"]
            for b in Broker.objects.filter(LookupCode__in=lookup_codes).values("LookupCode", "AccountName")
        }

        serializer = CategoriesHistoryValueSerializer(
            obj.categorieshistoryvalue_set.all(),
            many=True,
            context={**self.context, "broker_lookup": broker_lookup},
        )
        return serializer.data


class ClientSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ["id", "AccountName", "ClientLookupCode", "ClientID"]


class PolicySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Policy
        fields = ["id", "PolicyID", "PolicyNumber", "LineTypeCode", "StatusCode", "EffectiveDate", "ExpirationDate"]


class MarketedPolicySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketedPolicy
        fields = ["id", "MarketedPolicyID", "Name", "TypeOfBusiness", "EffectiveDate", "ExpirationDate", "SyncStatus"]


class CLSubmissionSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = CLSubmission
        fields = ["id", "client_name", "status_of_policy", "policy_effective_date", "quote_need_by", "is_draft", "created_at"]


class BORSubmissionSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = BORSubmission
        fields = ["id", "AgencyName", "InsuredName", "BusinessType", "created_at"]


class DocumentRequestSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentRequest
        fields = ["id", "AgencyName", "ClientName", "PolicyNumber", "created_at"]


class PolicyActivitySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyActivity
        fields = ["id", "ActivityCode", "PolicyNumber", "TransactionType", "Status", "TransactionDate", "ActivityID"]


class ClientRelatedDataSerializer(serializers.Serializer):
    policy_count = serializers.IntegerField()
    marketed_policy_count = serializers.IntegerField()
    cl_submission_count = serializers.IntegerField()
    bor_submission_count = serializers.IntegerField()
    document_request_count = serializers.IntegerField()
    policy_activity_count = serializers.IntegerField()
    policies = PolicySlimSerializer(many=True)
    marketed_policies = MarketedPolicySlimSerializer(many=True)
    cl_submissions = CLSubmissionSlimSerializer(many=True)
    bor_submissions = BORSubmissionSlimSerializer(many=True)
    document_requests = DocumentRequestSlimSerializer(many=True)
    policy_activities = PolicyActivitySlimSerializer(many=True)
