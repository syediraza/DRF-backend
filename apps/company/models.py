from django.db import models
from django.utils import timezone
from apps.core.models import User
from apps.broker.models import Broker
from apps.broker.models import Broker as Affiliate
from apps.broker.models import Broker as Affiliates
from apps.policy.models import PolicyLineTypeCode
from localflavor.us.us_states import STATE_CHOICES
from localflavor.us.forms import USStateField
from dateutil.rrule import rrule, DAILY, WEEKLY, MONTHLY
from datetime import timedelta


class Company(models.Model):
    AccountName = models.CharField(max_length=120, null=True, blank=True)
    ActivationDate = models.DateField(null=True, blank=True)
    ActivationReason = models.CharField(max_length=120, null=True, blank=True)
    ActivationStatus = models.CharField(max_length=20, null=True, blank=True)
    BusinessName = models.CharField(max_length=120, null=True, blank=True)
    BusinessPrefix = models.CharField(max_length=10, null=True, blank=True)
    BusinessSuffix = models.CharField(max_length=10, null=True, blank=True)
    CompanyID = models.IntegerField(null=True, blank=True)
    LookupCode = models.CharField(max_length=10, null=True, blank=True)
    PrimaryContactEmail = models.CharField(max_length=120, null=True, blank=True)
    PrimaryContactFirst = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactLast = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactMiddle = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactPhoneCountryCode = models.CharField(max_length=5, null=True, blank=True)
    PrimaryContactPhoneExtension = models.CharField(max_length=5, null=True, blank=True)
    PrimaryContactPhoneNumber = models.CharField(max_length=12, null=True, blank=True)
    PrimaryContactPhoneType = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactPrefix = models.CharField(max_length=30, null=True, blank=True)
    PrimaryContactSuffix = models.CharField(max_length=30, null=True, blank=True)
    Timestamp = models.DateTimeField(default=timezone.now)
    CountryOfOperation = models.CharField(max_length=60, null=True, blank=True)
    DoNotPurge = models.BooleanField(default=True)
    IsAgriculture = models.BooleanField(null=True, blank=True)
    IsBenefits = models.BooleanField(null=True, blank=True)
    IsBonds = models.BooleanField(null=True, blank=True)
    IsCommercial = models.BooleanField(null=True, blank=True)
    IsFinancialServices = models.BooleanField(null=True, blank=True)
    IsLifeAndHealth = models.BooleanField(null=True, blank=True)
    IsOther = models.BooleanField(null=True, blank=True)
    IsPersonal = models.BooleanField(null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.AccountName}"

    class Meta:
        verbose_name_plural = "Companies"
        managed = False
        db_table = 'company_company'

    def __str__(self):
        return self.list_record


class AccountValue(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE)
    AddressDescription = models.CharField(max_length=200, null=True, blank=True)
    BusinessDepartment = models.CharField(max_length=30, null=True, blank=True)
    BusinessJobTitle = models.CharField(max_length=60, null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    EmailAddress = models.CharField(max_length=100, null=True, blank=True)
    FaxCallPermission = models.CharField(max_length=20, null=True, blank=True)
    NumberType = models.CharField(max_length=100, null=True, blank=True)
    PhoneCountryCode = models.CharField(max_length=3, null=True, blank=True)
    PhoneDescription = models.CharField(max_length=100, null=True, blank=True)
    PhoneExtension = models.CharField(max_length=12, null=True, blank=True)
    PhoneNumber = models.CharField(max_length=12, null=True, blank=True)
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
    SiteID = models.CharField(max_length=100, null=True, blank=True)
    AccountEmail = models.CharField(max_length=100, null=True, blank=True)
    AccountEmailDescription = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        verbose_name_plural = "AccountValues"
        managed = False
        db_table = 'company_accountvalue'

    @property
    def list_record(self):
        return f"{self.id}: {self.AddressDescription}"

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
        managed = False
        db_table = 'company_address'


class AllStructuresSelectedOption(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=20, null=True,blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "2.a. Addresses"
        managed = False
        db_table = 'company_allstructuresselectedoption'


class StructureItems(models.Model):
    AccountValue = models.ForeignKey(AccountValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_structureitems'


class AccountStructureItem(models.Model):
    StructureItems = models.ForeignKey(StructureItems, on_delete=models.CASCADE)
    AgencyCode = models.CharField(max_length=3, null=True, blank=True)
    BranchCode = models.CharField(max_length=3, null=True, blank=True)
    DepartmentCode = models.CharField(max_length=3, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        verbose_name_plural = "3.d. AccountStructureItems"
        managed = False
        db_table = 'company_accountstructureitem'

    @property
    def list_record(self):
        return f"{self.StructureItems.AccountValue.Company.LookupCode}: " \
               f"{self.StructureItems.AccountValue.Company.AccountName} - {self.AgencyCode}: {self.BranchCode}"

    def __str__(self):
        return self.list_record


class BillingValue(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE)
    BrokerLookupCode = models.CharField(max_length=10, null=True, blank=True)
    ServiceChargeFlag = models.BooleanField(null=True, blank=True)
    InvoiceLayout = models.CharField(max_length=30, null=True, blank=True)
    InvoicePageBreak = models.CharField(max_length=30, null=True, blank=True)
    StatementLayout = models.CharField(max_length=30, null=True, blank=True)
    StatementPageBreak = models.CharField(max_length=30, null=True, blank=True)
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
    ReconciliationMethod = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        verbose_name_plural = "1.e. BillingValues"
        managed = False
        db_table = 'company_billingvalue'

    @property
    def list_record(self):
        return f"{self.id}"

    def __str__(self):
        return self.list_record


class BillingModeOption(models.Model):
    BillingValue = models.ForeignKey(BillingValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_billingmodeoption'


class CompanyStateCodeItemsValue(models.Model):
    BillingValue = models.ForeignKey(BillingValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'company_companystatecodeitemsvalue'


class CompanyStateCodeItem(models.Model):
    CompanyStateCodeItemsValue = models.ForeignKey(CompanyStateCodeItemsValue, on_delete=models.CASCADE)
    Code = models.CharField(max_length=10, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    State = models.CharField(max_length=2, null=True, blank=True)
    StateCodeID = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_companystatecodeitem'


class CategoriesHistoryValue(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE)
    DateConverted = models.DateField(null=True, blank=True)
    PriorAccountID = models.CharField(max_length=20, null=True, blank=True)
    UpdatedBy = models.CharField(max_length=20, null=True, blank=True)
    UpdatedDate = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_categorieshistoryvalue'


class AgencyDefinedCategorieItems(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'company_agencydefinedcategorieitems'


class AgencyDefinedCodeItem(models.Model):
    AgencyDefinedCategorieItems = models.ForeignKey(AgencyDefinedCategorieItems, on_delete=models.CASCADE)
    ADCCategory = models.CharField(max_length=100, null=True, blank=True)
    ADCOption = models.CharField(max_length=100, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    AppliesTo = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_agencydefinedcodeitem'


class RelationshipItems(models.Model):
    CategoriesHistoryValue = models.ForeignKey(CategoriesHistoryValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'company_relationshipitems'


class RelationshipItem(models.Model):
    RelationshipItems = models.ForeignKey(RelationshipItems, on_delete=models.CASCADE)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    IfRelatedAccountTypeIsClientIsProspect = models.BooleanField(null=True, blank=True)
    RelatedAccountLookupCode = models.CharField(max_length=30, null=True, blank=True)
    RelatedAccountType = models.CharField(max_length=20, null=True, blank=True)
    RelationshipID = models.IntegerField(null=True, blank=True)
    RelationshipRole = models.CharField(max_length=20, null=True, blank=True)
    RelationshipType = models.CharField(max_length=60, null=True, blank=True)

    class Meta:
        verbose_name_plural = "RelationshipItems"
        managed = False
        db_table = 'company_relationshipitem'

    @property
    def list_record(self):
        return self.RelatedAccountLookupCode

    def __str__(self):
        return self.list_record


class ComplianceIdentificationNumbersValue(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE)
    ComplianceFATCA = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'company_complianceidentificationnumbersvalue'


class IdentificationNumberItems(models.Model):
    ComplianceIdentificationNumbersValue = models.ForeignKey(ComplianceIdentificationNumbersValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'company_identificationnumberitems'


class IdentificationNumberItem(models.Model):
    IdentificationNumberItems = models.ForeignKey(IdentificationNumberItems, on_delete=models.CASCADE)
    Country = models.CharField(max_length=60, null=True, blank=True)
    Description = models.CharField(max_length=200, null=True, blank=True)
    ExpirationDate = models.DateField(null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    IdentificationNumber = models.CharField(max_length=10, null=True, blank=True)
    IdentificationNumberID = models.IntegerField(null=True, blank=True)
    Rating = models.CharField(max_length=10, null=True, blank=True)
    StateProvinceCode = models.CharField(max_length=20, null=True, blank=True)
    Type = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_identificationnumberitem'


class StatusOption(models.Model):
    IdentificationNumberItem = models.ForeignKey(IdentificationNumberItem, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_statusoption'


class SubcodeType(models.Model):
    Type = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Subcode Types"
        managed = False
        db_table = 'company_subcodetype'

    @property
    def list_record(self):
        return self.Type

    def __str__(self):
        return self.list_record


class SubcodeStatus(models.Model):
    Status = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Subcode Status"
        managed = False
        db_table = 'company_subcodestatus'

    @property
    def list_record(self):
        return self.Status

    def __str__(self):
        return self.list_record


class Subcode(models.Model):
    Active = models.BooleanField(null=True, blank=True)
    Status = models.ForeignKey(SubcodeStatus, on_delete=models.DO_NOTHING, blank=True, null=True)
    Company = models.ForeignKey(Company, on_delete=models.DO_NOTHING)
    Code = models.CharField(max_length=30, blank=True, null=True)
    Type = models.ForeignKey(SubcodeType, on_delete=models.DO_NOTHING, null=True, blank=True)
    Affiliate = models.ForeignKey(Broker, on_delete=models.DO_NOTHING, null=True, blank=True)
    AllAffiliates = models.BooleanField(null=True, blank=True)
    States = models.CharField(max_length=200, null=True, blank=True)
    Notes = models.TextField(null=True, blank=True)
    DLAvailable = models.BooleanField(null=True, blank=True)
    Confirmation = models.BooleanField(null=True, blank=True)
    CreatedOn = models.DateTimeField(default=timezone.now)
    CreatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='SubcodeCreatedBy')
    UpdatedOn = models.DateTimeField(null=True, blank=True)
    UpdatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, null=True, blank=True, related_name='SubcodeUpdatedBy')
    ConfirmedOn = models.DateTimeField(null=True, blank=True)
    ConfirmedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, null=True, blank=True, related_name='SubcodeConfirmedBy')

    class Meta:
        verbose_name_plural = "Subcodes"
        managed = False
        db_table = 'company_subcode'

    @property
    def list_record(self):
        return f'{self.Company} - {self.Code}'

    def __str__(self):
        return self.list_record


class SubcodeAccounts(models.Model):
    Affiliate = models.ForeignKey(Broker, on_delete=models.DO_NOTHING, blank=True, null=True)
    Subcode = models.ForeignKey(Subcode, on_delete=models.DO_NOTHING, blank=True, null=True)
    Username = models.CharField(max_length=120, null=True, blank=True)
    FirstName = models.CharField(max_length=120, null=True, blank=True)
    LastName = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Subcode Usernames"
        managed = False
        db_table = 'company_subcodeaccounts'

    @property
    def list_record(self):
        return f'{self.Subcode} - {self.Affiliate} - {self.Username}'

    def __str__(self):
        return self.list_record


class CompanyCoverage(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    PolicyLineTypeCode = models.ForeignKey(PolicyLineTypeCode, on_delete=models.CASCADE, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Company}, {self.PolicyLineTypeCode}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'company_companycoverage'


class CompanyInformation(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE)
    LogoFileLocation = models.CharField(max_length=120, blank=True, null=True)
    AskKodiakID = models.CharField(max_length=30, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.Company}, {self.LogoFileLocation}, {self.AskKodiakID}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'company_companyinformation'


class MarketInformation(models.Model):
    CompanyCoverage = models.ForeignKey(CompanyCoverage, on_delete=models.CASCADE, null=True, blank=True)
    AcceptUserIDContact = models.BooleanField(null=True, blank=True)
    UserIDContactInfo = models.CharField(max_length=120, null=True, blank=True)
    AcceptServiceCenter = models.BooleanField(null=True, blank=True)
    ServiceCenterInfo = models.CharField(max_length=120, null=True, blank=True)
    SubmissionLeadTime = models.CharField(max_length=120, null=True, blank=True)
    AcceptAutomaticRenewal = models.BooleanField(null=True, blank=True)
    RequestPolicyDocuments = models.TextField(null=True, blank=True)
    RequestLossRuns = models.TextField(null=True, blank=True)
    QuoteNewBusiness = models.TextField(null=True, blank=True)
    RenewalProcess = models.TextField(null=True, blank=True)
    AppetiteGuide = models.TextField(null=True, blank=True)
    BORGuidelines = models.TextField(null=True, blank=True)
    CommissionTable = models.TextField(null=True, blank=True)
    PaymentOptions = models.TextField(null=True, blank=True)
    Endorsements = models.TextField(null=True, blank=True)
    Billing = models.TextField(null=True, blank=True)
    Supplemental = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'company_marketinformation'


class NotificationCategory(models.Model):
    Category = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.Category}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = 'Notification Categories'
        managed = False
        db_table = 'company_notificationcategory'


class NotificationTag(models.Model):
    Tag = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.Tag}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = 'Notification Tags'
        ordering = ['Tag']
        managed = False
        db_table = 'company_notificationtag'


class NotificationSection(models.Model):
    Section = models.CharField(max_length=30)
    Description = models.CharField(max_length=120)

    @property
    def list_record(self):
        return f"{self.Section} {str(self.Description)}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = 'Notification Sections'
        managed = False
        db_table = 'company_notificationsection'


class RecurrenceType(models.TextChoices):
    NONE = 'none', 'None'
    DAILY = 'daily', 'Daily'
    WEEKLY = 'weekly', 'Weekly'
    MONTHLY = 'monthly', 'Monthly'

class CompanyNotification(models.Model):
    Title = models.CharField(max_length=255)
    Body = models.TextField()
    Created = models.DateTimeField(auto_now_add=True)
    LastUpdated = models.DateTimeField(auto_now=True)
    LastUpdatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, null=True, blank=True)
    Categories = models.ManyToManyField(NotificationCategory, related_name="categories", blank=True)
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True, related_name='Broker')
    Section = models.ForeignKey(NotificationSection, on_delete=models.DO_NOTHING, null=True, blank=True)
    Tags = models.ManyToManyField(NotificationTag, related_name="tags", blank=True)
    state = models.CharField(max_length=2, choices=STATE_CHOICES, null=True, blank=True)
    EventStartDateTime = models.DateTimeField(null=True, blank=True)
    EventEndDateTime = models.DateTimeField(null=True, blank=True)
    Affiliates = models.ManyToManyField(Affiliates, related_name='notifications', blank=True)

    ScheduledPublish = models.DateTimeField(null=True, blank=True)
    ExpireAt = models.DateTimeField(null=True, blank=True)
    Recurrence = models.CharField(
        max_length=10,
        choices=RecurrenceType.choices,
        default=RecurrenceType.NONE,
    )
    RecurrenceEndDate = models.DateTimeField(null=True, blank=True)

    def is_visible(self):
        now = timezone.now()
        if self.ScheduledPublish and now < self.ScheduledPublish:
            return False
        if self.ExpireAt and now > self.ExpireAt:
            return False
        return True

    def get_recurrence_dates(self):
        """Returns a list of datetimes this notification should recur on"""
        if self.Recurrence == RecurrenceType.NONE or not self.ScheduledPublish:
            return []

        freq_map = {
            RecurrenceType.DAILY: DAILY,
            RecurrenceType.WEEKLY: WEEKLY,
            RecurrenceType.MONTHLY: MONTHLY,
        }
        freq = freq_map.get(self.Recurrence)
        until = self.RecurrenceEndDate or timezone.now() + timedelta(days=30)

        return list(rrule(freq, dtstart=self.ScheduledPublish, until=until))

    class Meta:
        managed = False
        db_table = 'company_companynotification'

class UserNotificationHistory(models.Model):
    User = models.ForeignKey(User, on_delete=models.CASCADE)
    Notification = models.ForeignKey(CompanyNotification, on_delete=models.CASCADE)
    IsRead = models.BooleanField(default=False)
    ReadAt = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.User.username} - {self.Notification.Title}"

    class Meta:
        managed = False
        db_table = 'company_usernotificationhistory'
    
class CompanyAgencyCode(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='agency_codes')
    PLAgencyCode = models.CharField("PL Agency Code", max_length=20, null=True, blank=True)
    CLAgencyCode = models.CharField("CL Agency Code", max_length=20, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    Description = models.CharField(max_length=255, null=True, blank=True)
    Created = models.DateTimeField(auto_now_add=True)
    LastUpdated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.Company.AccountName} - PL: {self.PLAgencyCode or 'N/A'}, CL: {self.CLAgencyCode or 'N/A'}"

    class Meta:
        managed = False
        db_table = 'company_companyagencycode'
    
class CompanyNotes(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='company_notes')
    Notes = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Company Notes"
        managed = False
        db_table = 'company_companynotes'