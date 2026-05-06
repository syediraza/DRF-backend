from django.db import models
from django.core.exceptions import ObjectDoesNotExist


class Broker(models.Model):
    AccountName = models.CharField(max_length=120)
    ActivationReason = models.CharField(max_length=120, blank=True, null=True)
    ActivationStatus = models.CharField(max_length=10, blank=True, null=True)
    BrokerID = models.IntegerField(blank=True, null=True)
    BusinessName = models.CharField(max_length=120, blank=True, null=True)
    BusinessPrefix = models.CharField(max_length=10, blank=True, null=True)
    BusinessSuffix = models.CharField(max_length=10, blank=True, null=True)
    DoNotPurge = models.BooleanField(blank=True, null=True)
    LookupCode = models.CharField(max_length=10, blank=True, null=True)
    PrimaryContactEmail = models.CharField(max_length=120, blank=True, null=True)
    PrimaryContactFirst = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactLast = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactMiddle = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactPhoneCountryCode = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactPhoneExtension = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactPhoneNumber = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactPhoneType = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactPrefix = models.CharField(max_length=60, blank=True, null=True)
    PrimaryContactSuffix = models.CharField(max_length=60, blank=True, null=True)
    Timestamp = models.DateTimeField(blank=True, null=True)
    BrokerGUID = models.CharField(max_length=60, blank=True, null=True)
    IsAgriculture = models.BooleanField(blank=True, null=True)
    IsBenefits = models.BooleanField(blank=True, null=True)
    IsBonds = models.BooleanField(blank=True, null=True)
    IsCommercial = models.BooleanField(blank=True, null=True)
    IsFinancialServices = models.BooleanField(blank=True, null=True)
    IsLifeAndHealth = models.BooleanField(blank=True, null=True)
    IsOther = models.BooleanField(blank=True, null=True)
    IsPersonal = models.BooleanField(blank=True, null=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.AccountName} : {self.LookupCode}"

    def is_affiliate(self):
        try:
            if self.accountingvalue_set.first().CommissionPayable:
                return "Affiliate"
            else:
                return ""
        except AttributeError:
            pass

    def __str__(self):
        return self.list_record

    @property
    def avatar_image(self):
        try:
            avatar_obj = self.avatar_profile
        except ObjectDoesNotExist:
            return None
        return avatar_obj.avatar if avatar_obj and avatar_obj.avatar else None

    class Meta:
        managed = False
        db_table = 'broker_broker'


class BrokerAvatar(models.Model):
    broker = models.OneToOneField(Broker, on_delete=models.CASCADE, related_name='avatar_profile')
    avatar = models.ImageField(upload_to='media/broker/images/')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Broker Avatar"
        verbose_name_plural = "Broker Avatars"
        managed = False
        db_table = 'broker_brokeravatar'

    def __str__(self):
        return f"{self.broker.AccountName} Avatar"


class AccountValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    AddressDescription = models.CharField(max_length=120, blank=True, null=True)
    Comments = models.TextField(blank=True, null=True)
    FaxCountryCode = models.CharField(max_length=4, blank=True, null=True)
    FaxDescription = models.CharField(max_length=30, blank=True, null=True)
    FaxExtension = models.CharField(max_length=4, blank=True, null=True)
    FaxNumber = models.CharField(max_length=10, blank=True, null=True)
    PhoneCountryCode = models.CharField(max_length=4, blank=True, null=True)
    PhoneDescription = models.CharField(max_length=30, blank=True, null=True)
    PhoneExtension = models.CharField(max_length=4, blank=True, null=True)
    PhoneNumber = models.CharField(max_length=10, blank=True, null=True)
    SiteID = models.CharField(max_length=60, blank=True, null=True)
    Website = models.CharField(max_length=120, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_accountvalue'


class Address(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE, blank=True, null=True)
    City = models.CharField(max_length=120, blank=True, null=True)
    CountryCode = models.CharField(max_length=3, blank=True, null=True)
    County = models.CharField(max_length=30, blank=True, null=True)
    StateOrProvinceCode = models.CharField(max_length=2, blank=True, null=True)
    Street1 = models.CharField(max_length=60, blank=True, null=True)
    Street2 = models.CharField(max_length=60, blank=True, null=True)
    Street3 = models.CharField(max_length=60, blank=True, null=True)
    ZipOrPostalCode = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_address'


class AllStructuresSelectedOption(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE, blank=True, null=True)
    OptionName = models.CharField(max_length=16, blank=True, null=True)
    Value = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_allstructuresselectedoption'


class StructureItems(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_structureitems'


class AccountStructureItem(models.Model):
    StructureItems = models.ForeignKey(StructureItems, on_delete=models.CASCADE, blank=True, null=True)
    AgencyCode = models.CharField(max_length=3, blank=True, null=True)
    BranchCode = models.CharField(max_length=3, blank=True, null=True)
    DepartmentCode = models.CharField(max_length=3, blank=True, null=True)
    Flag = models.CharField(max_length=10, blank=True, null=True)
    ProfitCenterCode = models.CharField(max_length=4, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_accountstructureitem'


class AccountingValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    AutomaticallyPostToGeneralLedger = models.BooleanField(null=True, blank=True)
    BatchPaymentMethod = models.CharField(max_length=30, null=True, blank=True)
    BillBrokerNet = models.BooleanField(null=True, blank=True)
    CommissionPayable = models.BooleanField(null=True, blank=True)
    GeneralLedgerSubAccount = models.CharField(max_length=10, null=True, blank=True)
    InternalAgencyCode = models.CharField(max_length=10, null=True, blank=True)
    PremiumPayable = models.BooleanField(null=True, blank=True)
    Receivable = models.BooleanField(null=True, blank=True)
    Receives1099Form = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_accountingvalue'


class InternalAgencyExternalBrokerOption(models.Model):
    AccountingValue = models.ForeignKey(AccountingValue, on_delete=models.CASCADE, null=True, blank=True)
    OptionName = models.CharField(max_length=16, blank=True, null=True)
    Value = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_internalagencyexternalbrokeroption'


class BillingValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    AllowOnNewBusiness = models.BooleanField(null=True, blank=True)
    AllowOnRenewalBusiness = models.BooleanField(null=True, blank=True)
    ApplyLateChargesOnOverdueBalances = models.BooleanField(null=True, blank=True)
    IncludeCommissionsDue = models.BooleanField(null=True, blank=True)
    IncludeRetainedCommission = models.BooleanField(null=True, blank=True)
    InvoiceLayout = models.CharField(max_length=30, null=True, blank=True)
    InvoicePageBreak = models.CharField(max_length=30, null=True, blank=True)
    StatementLayout = models.CharField(max_length=30, null=True, blank=True)
    StatementPageBreak = models.CharField(max_length=30, null=True, blank=True)
    CountryOfOperationCode = models.CharField(max_length=3, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_billingvalue'


class CategoriesHistoryValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    DateConverted = models.DateField(null=True, blank=True)
    PriorAccountID = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_categorieshistoryvalue'


class RelationshipItems(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_relationshipitems'


class RelationshipItem(models.Model):
    RelationshipItems = models.ForeignKey(RelationshipItems, on_delete=models.CASCADE, null=True, blank=True)
    Flag = models.CharField(max_length=10, blank=True, null=True)
    IfRelatedAccountTypeIsClientIsProspect = models.BooleanField(blank=True, null=True)
    RelatedAccountLookupCode = models.CharField(max_length=10)
    RelatedAccountType = models.CharField(max_length=10)
    RelationshipID = models.IntegerField(blank=True, null=True)
    RelationshipRole = models.CharField(max_length=30)
    RelationshipType = models.CharField(max_length=30)

    class Meta:
        managed = False
        db_table = 'broker_relationshipitem'


class AgencyDefinedCategoryItems(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_agencydefinedcategoryitems'


class AgencyDefinedCodeItem(models.Model):
    AgencyDefinedCategoryItems = models.ForeignKey(AgencyDefinedCategoryItems, on_delete=models.CASCADE, null=True, blank=True)
    ADCCategory = models.CharField(max_length=30, blank=True, null=True)
    ADCOption = models.CharField(max_length=120, blank=True, null=True)
    Flag = models.CharField(max_length=10, blank=True, null=True)
    AppliesTo = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_agencydefinedcodeitem'


class ComplianceIdentificationNumbersValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    ComplianceFATCA = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_complianceidentificationnumbersvalue'


class IdentificationNumberItems(models.Model):
    ComplianceIdentificationNumbersValue = models.ForeignKey(ComplianceIdentificationNumbersValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_identificationnumberitems'


class IdentificationNumberItem(models.Model):
    IdentificationNumberItems = models.ForeignKey(IdentificationNumberItems, on_delete=models.CASCADE, null=True, blank=True)
    Country = models.CharField(max_length=30, blank=True, null=True)
    Description = models.CharField(max_length=120, blank=True, null=True)
    ExpirationDate = models.DateField(blank=True, null=True)
    Flag = models.CharField(max_length=10, blank=True, null=True)
    IdentificationNumber = models.CharField(max_length=30, blank=True, null=True)
    IdentificationNumberID = models.IntegerField(blank=True, null=True)
    Rating = models.CharField(max_length=30, blank=True, null=True)
    StateProvinceCode = models.CharField(max_length=2, blank=True, null=True)
    Type = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'broker_identificationnumberitem'


class StatusOption(models.Model):
    IdentificationNumberItem = models.ForeignKey(IdentificationNumberItem, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_statusoption'


class SalesValue(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    IsSalesManager = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_salesvalue'


class SalesTargetItems(models.Model):
    SalesValue = models.ForeignKey(SalesValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_salestargetitems'


class SalesTeamItems(models.Model):
    SalesValue = models.ForeignKey(SalesValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'broker_salesteamitems'


class BrokerInformation(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE)
    LogoFileLocation = models.CharField(max_length=120, blank=True, null=True)
    AskKodiakID = models.CharField(max_length=30, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.Broker}, {self.LogoFileLocation}, {self.AskKodiakID}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'broker_brokerinformation'


class BrokerAgencyCode(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, related_name='agency_codes')
    PLAgencyCode = models.CharField("PL Agency Code", max_length=20, null=True, blank=True)
    CLAgencyCode = models.CharField("CL Agency Code", max_length=20, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    Description = models.CharField(max_length=255, null=True, blank=True)
    Created = models.DateTimeField(auto_now_add=True)
    LastUpdated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.Broker.AccountName} - PL: {self.PLAgencyCode or 'N/A'}, CL: {self.CLAgencyCode or 'N/A'}"

    class Meta:
        managed = False
        db_table = 'broker_brokeragencycode'
    
class CarriarBroker(Broker):
    class Meta:
        proxy = True
        verbose_name = 'Carrier Broker'
        verbose_name_plural = 'Carrier Brokers'

class AffiliateBroker(Broker):
    class Meta:
        proxy = True
        verbose_name = 'Affiliate Broker'
        verbose_name_plural = 'Affiliate Brokers'

class BrokerNotes(models.Model):
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, related_name='broker_notes')
    Notes = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Broker Notes"
        managed = False
        db_table = 'broker_brokernotes'
