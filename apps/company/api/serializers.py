from rest_framework import serializers

from apps.broker.models import Broker
from apps.client.models import Client
from apps.company.models import (
    AccountStructureItem,
    AccountValue,
    Address,
    AgencyDefinedCategorieItems,
    AgencyDefinedCodeItem,
    AllStructuresSelectedOption,
    BillingModeOption,
    BillingValue,
    CategoriesHistoryValue,
    Company,
    CompanyAgencyCode,
    CompanyCoverage,
    CompanyInformation,
    CompanyNotes,
    CompanyNotification,
    ComplianceIdentificationNumbersValue,
    IdentificationNumberItem,
    IdentificationNumberItems,
    RelationshipItem,
    RelationshipItems,
    StatusOption,
    StructureItems,
    Subcode,
    SubcodeStatus,
    SubcodeType,
)


class SubcodeSlimSerializer(serializers.ModelSerializer):
    affiliate_lookup_code = serializers.CharField(source="Affiliate.LookupCode", read_only=True)
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True)

    class Meta:
        model = Subcode
        fields = [
            "id",
            "Code",
            "Active",
            "States",
            "Notes",
            "affiliate_lookup_code",
            "affiliate_name",
        ]


class SubcodeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubcodeType
        fields = ["id", "Type"]


class SubcodeStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubcodeStatus
        fields = ["id", "Status"]


class SubcodeCompanySlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "AccountName"]


class SubcodeAffiliateSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = ["id", "AccountName"]


class SubcodeSerializer(serializers.ModelSerializer):
    Company = SubcodeCompanySlimSerializer(read_only=True)
    Type = SubcodeTypeSerializer(read_only=True)
    Status = SubcodeStatusSerializer(read_only=True)
    Affiliate = SubcodeAffiliateSlimSerializer(read_only=True)
    company_name = serializers.CharField(source="Company.AccountName", read_only=True)
    type_name = serializers.CharField(source="Type.Type", read_only=True, allow_null=True)
    status_name = serializers.CharField(source="Status.Status", read_only=True, allow_null=True)
    affiliate_name = serializers.CharField(source="Affiliate.AccountName", read_only=True, allow_null=True)
    created_by_name = serializers.CharField(source="CreatedBy.username", read_only=True)
    updated_by_name = serializers.CharField(source="UpdatedBy.username", read_only=True, allow_null=True)

    class Meta:
        model = Subcode
        fields = [
            "id",
            "Code",
            "Active",
            "AllAffiliates",
            "States",
            "Notes",
            "DLAvailable",
            "Confirmation",
            "Company",
            "company_name",
            "Type",
            "type_name",
            "Status",
            "status_name",
            "Affiliate",
            "affiliate_name",
            "created_by_name",
            "updated_by_name",
            "CreatedOn",
            "CreatedBy",
            "UpdatedOn",
            "UpdatedBy",
            "ConfirmedOn",
            "ConfirmedBy",
        ]


class SubcodeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcode
        fields = [
            "Code",
            "Active",
            "AllAffiliates",
            "States",
            "Notes",
            "DLAvailable",
            "Confirmation",
            "Company",
            "Type",
            "Status",
            "Affiliate",
            "CreatedBy",
            "CreatedOn",
            "ConfirmedBy",
            "ConfirmedOn",
        ]


class CompanyCoverageSlimSerializer(serializers.ModelSerializer):
    policy_line_type_code = serializers.CharField(
        source="PolicyLineTypeCode.TypeCode",
        read_only=True,
    )
    policy_line_description = serializers.CharField(
        source="PolicyLineTypeCode.Description",
        read_only=True,
    )

    class Meta:
        model = CompanyCoverage
        fields = ["id", "policy_line_type_code", "policy_line_description"]


class CompanyNotificationSlimSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNotification
        fields = ["id", "Title", "Created", "ScheduledPublish", "ExpireAt"]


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


class CompanyAccountValueSerializer(serializers.ModelSerializer):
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
            "BusinessDepartment",
            "BusinessJobTitle",
            "Comments",
            "EmailAddress",
            "EmailAddress2",
            "AccountEmail",
            "AccountEmailDescription",
            "PhoneCountryCode",
            "PhoneDescription",
            "PhoneExtension",
            "PhoneNumber",
            "FaxCountryCode",
            "FaxDescription",
            "FaxExtension",
            "FaxNumber",
            "MobileCountryCode",
            "MobileDescription",
            "MobileExtension",
            "MobileNumber",
            "Website",
            "WebsiteDescription",
            "SiteID",
            "addresses",
            "structure_items",
            "structure_options",
        ]


class BillingModeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillingModeOption
        fields = ["id", "OptionName", "Value"]


class CompanyBillingValueSerializer(serializers.ModelSerializer):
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
            "IsBillingCompany",
            "IsIssuingCompany",
            "IsParentCompany",
            "IssuesBinders",
            "ReconciliationMethod",
            "billing_mode_options",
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
            return Client.objects.filter(ClientLookupCode=code).values_list("AccountName", flat=True).first()
        if ctype == "BROK":
            return Broker.objects.filter(LookupCode=code).values_list("AccountName", flat=True).first()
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


class AgencyDefinedCategorieItemsSerializer(serializers.ModelSerializer):
    agency_defined_code_items = AgencyDefinedCodeItemSerializer(
        source="agencydefinedcodeitem_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = AgencyDefinedCategorieItems
        fields = ["id", "agency_defined_code_items"]


class CategoriesHistoryValueSerializer(serializers.ModelSerializer):
    relationship_groups = RelationshipItemsSerializer(source="relationshipitems_set", many=True, read_only=True)
    agency_defined_category_items = AgencyDefinedCategorieItemsSerializer(
        source="agencydefinedcategorieitems_set",
        many=True,
        read_only=True,
    )

    class Meta:
        model = CategoriesHistoryValue
        fields = [
            "id",
            "DateConverted",
            "PriorAccountID",
            "UpdatedBy",
            "UpdatedDate",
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


class CompanyInformationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyInformation
        fields = ["id", "LogoFileLocation", "AskKodiakID"]


class CompanyAgencyCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyAgencyCode
        fields = ["id", "PLAgencyCode", "CLAgencyCode", "Flag", "Description", "Created", "LastUpdated"]


class CompanyNotesSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNotes
        fields = ["id", "Notes"]


class CompanyListSerializer(serializers.ModelSerializer):
    subcode_count = serializers.IntegerField(read_only=True)
    company_coverage_count = serializers.IntegerField(read_only=True)
    company_notification_count = serializers.IntegerField(read_only=True)
    account_relationships = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = [
            "id",
            "AccountName",
            "BusinessName",
            "CompanyID",
            "LookupCode",
            "PrimaryContactEmail",
            "PrimaryContactFirst",
            "PrimaryContactLast",
            "ActivationStatus",
            "Timestamp",
            "subcode_count",
            "company_coverage_count",
            "company_notification_count",
            "account_relationships",
        ]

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


class CompanyWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            "AccountName",
            "ActivationDate",
            "ActivationReason",
            "ActivationStatus",
            "CompanyID",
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
            "CountryOfOperation",
            "IsAgriculture",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
        ]


class CompanyDetailSerializer(serializers.ModelSerializer):
    account_values = CompanyAccountValueSerializer(source="accountvalue_set", many=True, read_only=True)
    billing_values = CompanyBillingValueSerializer(source="billingvalue_set", many=True, read_only=True)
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
    company_information = CompanyInformationSerializer(source="companyinformation_set", many=True, read_only=True)
    agency_codes = CompanyAgencyCodeSerializer(many=True, read_only=True)
    company_notes = CompanyNotesSerializer(many=True, read_only=True)

    class Meta:
        model = Company
        fields = [
            "id",
            "AccountName",
            "ActivationDate",
            "ActivationReason",
            "ActivationStatus",
            "CompanyID",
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
            "CountryOfOperation",
            "IsAgriculture",
            "IsBenefits",
            "IsBonds",
            "IsCommercial",
            "IsFinancialServices",
            "IsLifeAndHealth",
            "IsOther",
            "IsPersonal",
            "account_values",
            "billing_values",
            "categories_history_values",
            "compliance_identification_values",
            "company_information",
            "agency_codes",
            "company_notes",
        ]


class CompanyRelatedDataSerializer(serializers.Serializer):
    subcode_count = serializers.IntegerField()
    company_coverage_count = serializers.IntegerField()
    company_notification_count = serializers.IntegerField()
    subcodes = SubcodeSlimSerializer(many=True)
    company_coverages = CompanyCoverageSlimSerializer(many=True)
    company_notifications = CompanyNotificationSlimSerializer(many=True)
