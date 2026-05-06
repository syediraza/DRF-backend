from django.db import models
import django.utils.timezone
from apps.core.models import Account, User
from apps.broker.models import Broker


class Client(models.Model):
    AccountName = models.CharField(max_length=120, null=True, blank=True)
    AdditionalContactFirst = models.CharField(max_length=30, null=True, blank=True)
    AdditionalContactLast = models.CharField(max_length=30, null=True, blank=True)
    AdditionalContactMiddle = models.CharField(max_length=30, null=True, blank=True)
    AdditionalContactPrefix = models.CharField(max_length=30, null=True, blank=True)
    AdditionalContactSuffix = models.CharField(max_length=30, null=True, blank=True)
    BusinessName = models.CharField(max_length=120, null=True, blank=True)
    BusinessPrefix = models.CharField(max_length=30, null=True, blank=True)
    BusinessSuffix = models.CharField(max_length=30, null=True, blank=True)
    DUNS = models.CharField(max_length=10, null=True, blank=True)
    ClientID = models.IntegerField(null=True, blank=True)
    ClientLookupCode = models.CharField(max_length=10, null=True, blank=True)
    InActivateReason = models.CharField(max_length=120, null=True, blank=True)
    IsBenefits = models.BooleanField(null=True, blank=True)
    IsBonds = models.BooleanField(null=True, blank=True)
    IsCommercial = models.BooleanField(null=True, blank=True)
    IsFinancialServices = models.BooleanField(null=True, blank=True)
    IsLifeAndHealth = models.BooleanField(null=True, blank=True)
    IsOther = models.BooleanField(null=True, blank=True)
    IsPersonal = models.BooleanField(null=True, blank=True)
    IsProspectFlag = models.BooleanField(null=True, blank=True)
    PrimaryContactCallPermission = models.BooleanField(null=True, blank=True)
    PrimaryContactEmail = models.CharField(max_length=120, null=True, blank=True)
    PrimaryContactExtension = models.CharField(max_length=5, null=True, blank=True)
    PrimaryContactFirst = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactLast = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactMiddle = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactNumber = models.CharField(max_length=14, null=True, blank=True)
    PrimaryContactNumberType = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactPrefix = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactSuffix = models.CharField(max_length=30, null=True, blank=True)
    Timestamp = models.DateTimeField(default=django.utils.timezone.now)
    IsAgriculture = models.BooleanField(null=True, blank=True)
    PrimaryContactCountryCode = models.CharField(max_length=3, null=True, blank=True)
    AccountSourceID = models.IntegerField(null=True, blank=True)
    ClientGUID = models.CharField(max_length=60, null=True, blank=True)
    DoNotPurge = models.BooleanField(default=True)
    NAICS = models.IntegerField(null=True, blank=True)
    NAICSDescription = models.CharField(max_length=300, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)
    SyncMessage = models.TextField(null=True, blank=True)
    CreatedBy = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    CreatedOn = models.DateTimeField(default=django.utils.timezone.now, null=True, blank=True)
    broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    epic_broker_id = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Clients"
        managed = False
        db_table = 'client_client'

    @property
    def list_record(self):
        return f"{self.id} : {self.AccountName}: ClientID: {self.ClientID}: ClientLookupCode: {self.ClientLookupCode}"

    def __str__(self):
        return self.list_record

    @staticmethod
    def transpose(in_value):
        if in_value == 'AccountName':
            out_value = 'ClientName'
        else:
            out_value = in_value
        return out_value


class AccountValue(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    AddressDescription = models.CharField(max_length=200, null=True, blank=True)
    BusinessDepartment = models.CharField(max_length=30, null=True, blank=True)
    BusinessJobTitle = models.CharField(max_length=60, null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    EmailAddress = models.CharField(max_length=100, null=True, blank=True)
    Extension = models.CharField(max_length=10, null=True, blank=True)
    FaxCallPermission = models.CharField(max_length=20, null=True, blank=True)
    PhoneCountryCode = models.CharField(max_length=3, null=True, blank=True)
    NumberDescription = models.CharField(max_length=100, null=True, blank=True)
    NumberType = models.CharField(max_length=100, null=True, blank=True)
    Number = models.CharField(max_length=12, null=True, blank=True)
    NumberCallPermission = models.CharField(max_length=20, null=True, blank=True)
    FaxCountryCode = models.CharField(max_length=3, null=True, blank=True)
    FaxDescription = models.CharField(max_length=100, null=True, blank=True)
    FaxExtension = models.CharField(max_length=10, null=True, blank=True)
    FaxNumber = models.CharField(max_length=12, null=True, blank=True)
    MobileCountryCode = models.CharField(max_length=3, null=True, blank=True)
    MobileDescription = models.CharField(max_length=100, null=True, blank=True)
    MobileExtension = models.CharField(max_length=10, null=True, blank=True)
    MobileNumber = models.CharField(max_length=12, null=True, blank=True)
    ResidenceCountryCode = models.CharField(max_length=3, null=True, blank=True)
    ResidenceDescription = models.CharField(max_length=100, null=True, blank=True)
    ResidenceExtension = models.CharField(max_length=10, null=True, blank=True)
    ResidenceNumber = models.CharField(max_length=12, null=True, blank=True)
    BusinessCountryCode = models.CharField(max_length=3, null=True, blank=True)
    BusinessDescription = models.CharField(max_length=100, null=True, blank=True)
    BusinessExtension = models.CharField(max_length=10, null=True, blank=True)
    BusinessNumber = models.CharField(max_length=12, null=True, blank=True)
    EmailAddress2 = models.CharField(max_length=100, null=True, blank=True)
    Website = models.CharField(max_length=100, null=True, blank=True)
    WebsiteDescription = models.CharField(max_length=100, null=True, blank=True)
    SiteID = models.IntegerField(null=True, blank=True)
    AccountEmail = models.CharField(max_length=100, null=True, blank=True)
    AccountEmailDescription = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        verbose_name_plural = "AccountValues"
        managed = False
        db_table = 'client_accountvalue'

    # @property
    # def list_record(self):
    #     return f"EOS ID: {self.id}, Epic ID: {self.Client.ClientID}, LookupCode: {self.Client.ClientLookupCode}, Name: {self.Client.AccountName}"

    # def __str__(self):
    #     return self.list_record


class BillingValue(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    BrokerLookupCode = models.CharField(max_length=10, null=True, blank=True)
    ServiceChargeFlag = models.BooleanField(null=True, blank=True, default=False)
    InvoiceLayout = models.CharField(max_length=120, null=True, blank=True, default="* P&C Invoices")
    InvoicePageBreak = models.CharField(max_length=30, null=True, blank=True, default="Client")
    StatementLayout = models.CharField(max_length=30, null=True, blank=True)
    StatementPageBreak = models.CharField(max_length=30, null=True, blank=True, default="Account")
    BillBrokerNet = models.BooleanField(null=True, blank=True)
    CPAAuthorized = models.CharField(max_length=10, null=True, blank=True)
    AllowOnNewBusiness = models.BooleanField(null=True, blank=True)
    AllowOnRenewalBusiness = models.BooleanField(null=True, blank=True)
    GeneralLedgerSubAccount = models.CharField(max_length=10, null=True, blank=True)
    BatchPaymentMethod = models.CharField(max_length=20, null=True, blank=True)
    BillingCompanyID = models.IntegerField(null=True, blank=True)
    CompanyStateCodeItemsValue = models.CharField(max_length=20, null=True, blank=True)
    IsBillingCompany = models.BooleanField(null=True, blank=True)
    IsIssuingCompany = models.BooleanField(null=True, blank=True)
    IsParentCompany = models.BooleanField(null=True, blank=True)
    IssuesBinders = models.BooleanField(null=True, blank=True)
    ParentCompanyID = models.IntegerField(null=True, blank=True)
    ReconciliationMethod = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        verbose_name_plural = "BillingValues"
        managed = False
        db_table = 'client_billingvalue'

    @property
    def list_record(self):
        return f"{self.id}"

    def __str__(self):
        return self.list_record


class CategoriesHistoryValue(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    DateConverted = models.DateField(null=True, blank=True, default=django.utils.timezone.now)
    PriorAccountID = models.CharField(max_length=20, null=True, blank=True)
    UpdatedBy = models.CharField(max_length=20, null=True, blank=True)
    UpdatedDate = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'client_categorieshistoryvalue'


class ConfidentialClientAccessValue(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = ""
        managed = False
        db_table = 'client_confidentialclientaccessvalue'

    @property
    def list_record(self):
        return f"{self.Client.ClientLookupCode}: {self.Client.AccountName}"

    def __str__(self):
        return self.list_record


class Structure(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Structures"
        managed = False
        db_table = 'client_structure'

    @property
    def list_record(self):
        return f"EOS ID: {self.id}, Epic ID: {self.AccountValue.Client.ClientID}, " \
               f"LookupCode: {self.AccountValue.Client.ClientLookupCode}, " \
               f"Name: {self.AccountValue.Client.AccountName}"

    def __str__(self):
        return self.list_record


class AgencyStructureItem(models.Model):
    Structure = models.ForeignKey(Structure, on_delete=models.CASCADE)
    AgencyCode = models.CharField(max_length=3, null=True, blank=True, default="PIA")
    BranchCode = models.CharField(max_length=3, null=True, blank=True, default="AFF")
    DepartmentCode = models.CharField(max_length=3, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        verbose_name_plural = "StructureItems"
        managed = False
        db_table = 'client_agencystructureitem'

    @property
    def list_record(self):
        return f"EOS ID: {self.id}, Epic ID: {self.Structure.AccountValue.Client.ClientID}, " \
               f"LookupCode: {self.Structure.AccountValue.Client.ClientLookupCode}, " \
               f"AgencyCode: {self.AgencyCode}, " \
               f"BranchCode: {self.BranchCode}, " \
               f"DepartmentCode: {self.DepartmentCode}"

    def __str__(self):
        return self.list_record


class AgencyDefinedCategories(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "AgencyDefinedCategories"
        managed = False
        db_table = 'client_agencydefinedcategories'

    @property
    def list_record(self):
        return f"{self.CategoriesHistoryValue.Client.ClientLookupCode}:" \
               f" {self.CategoriesHistoryValue.Client.AccountName}"

    def __str__(self):
        return self.list_record


class AgencyDefinedCodeItem(models.Model):
    AgencyDefinedCategories = models.ForeignKey(AgencyDefinedCategories, on_delete=models.CASCADE)
    ADCCategory = models.CharField(max_length=60, blank=True, null=True)
    ADCOption = models.CharField(max_length=100, blank=True, null=True)
    Flag = models.CharField(max_length=10, blank=True, null=True)
    AppliesTo = models.CharField(max_length=5, blank=True, null=True)

    class Meta:
        verbose_name_plural = "AgencyDefinedCodeItems"
        managed = False
        db_table = 'client_agencydefinedcodeitem'

    @property
    def list_record(self):
        return f"{self.AgencyDefinedCategories.CategoriesHistoryValue.Client.ClientLookupCode}: " \
               f"{self.AgencyDefinedCategories.CategoriesHistoryValue.Client.AccountName}: " \
               f"{self.ADCCategory}: {self.ADCOption}"

    def __str__(self):
        return self.list_record


class Relationships(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "Relationships"
        managed = False
        db_table = 'client_relationships'

    @property
    def list_record(self):
        return f"{self.CategoriesHistoryValue.Client.ClientLookupCode}: " \
               f"{self.CategoriesHistoryValue.Client.AccountName}"

    def __str__(self):
        return self.list_record


class RelationshipItem(models.Model):
    Relationships = models.ForeignKey(Relationships, on_delete=models.CASCADE)
    Flag = models.CharField(max_length=10, null=True, blank=True, default='Insert')
    IfRelatedAccountTypeIsClientIsProspect = models.BooleanField(null=True, blank=True, default=False)
    RelatedAccountLookupCode = models.CharField(max_length=30, null=True, blank=True)
    RelatedAccountType = models.CharField(max_length=10, null=True, blank=True, default='BROK')
    RelationshipID = models.IntegerField(null=True, blank=True)
    RelationshipRole = models.CharField(max_length=30, null=True, blank=True, default="Affiliate Broker")
    RelationshipType = models.CharField(max_length=60, null=True, blank=True, default="Epic Affiliate Broker/Client")

    class Meta:
        verbose_name_plural = "RelationshipItems"
        managed = False
        db_table = 'client_relationshipitem'

    @property
    def list_record(self):
        return f"{self.Relationships.CategoriesHistoryValue.Client.ClientLookupCode}: " \
               f"{self.Relationships.CategoriesHistoryValue.Client.AccountName}: " \
               f"{self.RelationshipType}: {self.RelationshipRole}: {self.RelatedAccountLookupCode}"

    def __str__(self):
        return self.list_record


class ConfidentialClientAccessAllSelectedOption(models.Model):
    ConfidentialClientAccessValue = models.ForeignKey(ConfidentialClientAccessValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, blank=True, null=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "ConfidentialClientAccessAllSelectedOption"
        managed = False
        db_table = 'client_confidentialclientaccessallselectedoption'

    @property
    def list_record(self):
        return f"{self.ConfidentialClientAccessValue.Client.ClientLookupCode}: " \
               f"{self.ConfidentialClientAccessValue.Client.AccountName}: {self.OptionName}: {self.Value}"

    def __str__(self):
        return self.list_record


class ServicingContacts(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE, blank=True, null=True)

    @property
    def list_record(self):
        return f"EOS ID: {self.id}, Epic ID: {self.Client.ClientID}, " \
               f"LookupCode: {self.Client.ClientLookupCode} "

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'client_servicingcontacts'


class ClientServicingContacts(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        verbose_name_plural = "ServicingContacts"
        managed = False
        db_table = 'client_clientservicingcontacts'


class ServicingRoleItem(models.Model):
    ServicingContacts = models.ForeignKey(ServicingContacts, on_delete=models.CASCADE)
    Description = models.CharField(max_length=600, blank=True, null=True)
    EmployeeLookupCode = models.CharField(max_length=10, blank=True, null=True)
    Role = models.CharField(max_length=600, blank=True, null=True)
    Code = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        verbose_name_plural = "1.p. ServicingRoleItem"
        managed = False
        db_table = 'client_servicingroleitem'

    @property
    def list_record(self):
        return f"{self.Code} - {self.EmployeeLookupCode}"

    def __str__(self):
        return self.list_record

    def __repr__(self):
        return self.list_record


class FormatOption(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, blank=True, null=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "FormatOption"
        managed = False
        db_table = 'client_formatoption'

    @property
    def list_record(self):
        return f"{self.Client.ClientLookupCode}: {self.Client.AccountName}: {self.OptionName}: {self.Value}"

    def __str__(self):
        return self.list_record


class InActivateOption(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, blank=True, null=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "InActivateOption"
        managed = False
        db_table = 'client_inactivateoption'

    @property
    def list_record(self):
        return f"{self.Client.ClientLookupCode}: {self.Client.AccountName}: {self.OptionName}: {self.Value}"

    def __str__(self):
        return self.list_record


class EmployeeBenefitsValue(models.Model):
    Client = models.ForeignKey(Client, on_delete=models.CASCADE)
    CobraAdministration = models.CharField(max_length=30, blank=True, null=True)
    ERISAEffectiveDate = models.DateField(blank=True, null=True)
    ERISAExpirationDate = models.DateField(blank=True, null=True)
    Form5500Required = models.BooleanField(blank=True, null=True)
    FullTimeEquivalent = models.IntegerField(blank=True, null=True)
    FullTimeEquivalentAsOf = models.DateField(blank=True, null=True)
    HIPAASelected = models.BooleanField(blank=True, null=True)
    HIPAASignedDate = models.DateField(blank=True, null=True)
    NumberEligible = models.IntegerField(blank=True, null=True)
    NumberEligibleAsOf = models.DateField(blank=True, null=True)
    NumberOfEmployees = models.IntegerField(blank=True, null=True)
    NumberOfEmployeesAsOf = models.DateField(blank=True, null=True)
    NumberOfRetirees = models.IntegerField(blank=True, null=True)
    NumberOfRetireesAsOf = models.DateField(blank=True, null=True)
    VerifiedDate = models.DateField(blank=True, null=True)
    WrapDocument = models.BooleanField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "EmployeeBenefitsValue"
        managed = False
        db_table = 'client_employeebenefitsvalue'

    @property
    def list_record(self):
        return f"{self.Client.ClientLookupCode}: {self.Client.AccountName}"

    def __str__(self):
        return self.list_record


class Address(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE)
    City = models.CharField(max_length=200, blank=True, null=True)
    CountryCode = models.CharField(max_length=20, blank=True, null=True)
    County = models.CharField(max_length=100, blank=True, null=True)
    StateOrProvinceCode = models.CharField(max_length=100, blank=True, null=True)
    Street1 = models.CharField(max_length=100, blank=True, null=True)
    Street2 = models.CharField(max_length=100, blank=True, null=True)
    Street3 = models.CharField(max_length=100, blank=True, null=True)
    ZipOrPostalCode = models.CharField(max_length=12, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Addresses"
        managed = False
        db_table = 'client_address'

    # @property
    # def list_record(self):
    #     return f"EOS ID: {self.id}, Epic ID: {self.AccountValue.Client.ClientID}, " \
    #            f"LookupCode: {self.AccountValue.Client.ClientLookupCode}, " \
    #            f"Name: {self.AccountValue.Client.AccountName} Address1: {self.Street1}, City: {self.City}, " \
    #            f"State: {self.StateOrProvinceCode}, Zip: {self.ZipOrPostalCode}"

    # def __str__(self):
    #     return self.list_record


class AllStructuresSelectedOption(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=12, blank=True, null=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'client_allstructuresselectedoption'


class BillingModeOption(models.Model):
    BillingValue = models.ForeignKey(BillingValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=12, null=True, blank=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'client_billingmodeoption'


class DefaultServicingRoleItem(models.Model):
    Account = models.ForeignKey(Account, on_delete=models.DO_NOTHING)
    ordering = models.IntegerField()
    Description = models.CharField(max_length=120, blank=True, null=True)
    EmployeeLookupCode = models.CharField(max_length=10, blank=True, null=True)
    Role = models.CharField(max_length=600, blank=True, null=True)
    Code = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Default Service Roles"
        managed = False
        db_table = 'client_defaultservicingroleitem'

    @property
    def list_record(self):
        return f"ID: {self.id}, {self.Account}, {self.ordering}, {self.Role}, {self.EmployeeLookupCode}"

    def __str__(self):
        return self.list_record
