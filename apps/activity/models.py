from django.utils import timezone
from django.db import models
from apps.company.models import Company
from apps.broker.models import Broker
from apps.policy.models import Policy
from apps.client.models import Client
from apps.core.models import User
from apps.broker.models import Broker as Affiliate
import django.utils.timezone


class Activity(models.Model):
    AccountID = models.IntegerField(null=True, blank=True)
    AccountTypeCode = models.CharField(max_length=10, null=True, blank=True)
    ActivityCode = models.CharField(max_length=4, null=True, blank=True)
    ActivityID = models.IntegerField(null=True, blank=True)
    AgencyCode = models.CharField(max_length=4, null=True, blank=True)
    AssociatedToID = models.IntegerField(null=True, blank=True)
    AssociatedToType = models.CharField(max_length=60, null=True, blank=True)
    BranchCode = models.CharField(max_length=4, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    Priority = models.CharField(max_length=10, null=True, blank=True)
    Timestamp = models.DateTimeField(default=timezone.now, null=True, blank=True)
    WhoOwnerCode = models.CharField(max_length=10, null=True, blank=True)
    CategoryID = models.IntegerField(null=True, blank=True)
    GeneralLedgerItemIDForAssociatedToID = models.IntegerField(null=True, blank=True)
    EnteredDate = models.DateTimeField(default=timezone.now, null=True, blank=True)
    AttachmentsYesNo = models.BooleanField(null=True, blank=True)
    LastUpdatedDate = models.DateTimeField(default=timezone.now, null=True, blank=True)
    AssociatedToGUID = models.CharField(max_length=120, null=True, blank=True)
    LineID = models.IntegerField(null=True, blank=True)
    SMS = models.BooleanField(null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.ActivityID}: {self.ActivityCode}: {self.AccountTypeCode}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Activities"
        managed = False
        db_table = 'activity_activity'


class CloseDetailValue(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE, blank=True, null=True)
    ActualCost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    ActualTimeHours = models.IntegerField(null=True, blank=True)
    ActualTimeMinutes = models.IntegerField(null=True, blank=True)
    ClosedReason = models.CharField(max_length=120, null=True, blank=True)
    ClosedStatus = models.CharField(max_length=20, null=True, blank=True)
    IgnoreOpenTasks = models.BooleanField(null=True, blank=True)
    AverageCost = models.IntegerField(null=True, blank=True)
    AverageTimeHours = models.IntegerField(null=True, blank=True)
    AverageTimeMinutes = models.IntegerField(null=True, blank=True)
    Duration = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_closedetailvalue'


class DetailValue(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    ContactName = models.CharField(max_length=120, null=True, blank=True)
    ContactNumberEmail = models.CharField(max_length=120, null=True, blank=True)
    ContactVia = models.CharField(max_length=10, null=True, blank=True)
    FollowUpEndDate = models.DateField(null=True, blank=True)
    FollowUpEndTime = models.TimeField(null=True, blank=True)
    FollowUpStartDate = models.DateField(auto_now_add=True, null=True, blank=True)
    FollowUpStartTime = models.TimeField(null=True, blank=True)
    IssuingCompanyLookupCode = models.CharField(max_length=10, null=True, blank=True)
    PremiumPayableLookupCode = models.CharField(max_length=10, null=True, blank=True)
    PremiumPayableTypeCode = models.CharField(max_length=10, null=True, blank=True)
    ReminderDate = models.DateField(null=True, blank=True)
    ReminderTime = models.TimeField(null=True, blank=True)
    ContactPhoneCountryCode = models.CharField(max_length=10, null=True, blank=True)
    Amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    AmountQualifier = models.CharField(max_length=10, null=True, blank=True)
    Update = models.CharField(max_length=10, null=True, blank=True)
    ContactID = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_detailvalue'


class Notes(models.Model):
    DetailValue = models.ForeignKey(DetailValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'activity_notes'


class StatusOption(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_statusoption'


class Tasks(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'activity_tasks'


class TaskItem(models.Model):
    Tasks = models.ForeignKey(Tasks, on_delete=models.CASCADE)
    Description = models.CharField(max_length=100, null=True, blank=True)
    DueDate = models.DateField(null=True, blank=True)
    DueTime = models.DateTimeField(null=True, blank=True)
    Flag = models.CharField(max_length=20, null=True, blank=True)
    Owner = models.CharField(max_length=12, null=True, blank=True)
    OwnerType = models.CharField(max_length=30, blank=True, null=True)
    StartDate = models.DateField(null=True, blank=True)
    StartTime = models.DateTimeField(null=True, blank=True)
    Status = models.CharField(max_length=30, null=True, blank=True)
    TaskID = models.IntegerField(null=True, blank=True)
    OrderNumber = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_taskitem'


class TaskNotes(models.Model):
    TaskItem = models.ForeignKey(TaskItem, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'activity_tasknotes'


class NoteItem(models.Model):
    Notes = models.ForeignKey(Notes, on_delete=models.CASCADE, null=True, blank=True)
    TaskNotes = models.ForeignKey(TaskNotes, on_delete=models.CASCADE, null=True, blank=True)
    AccessLevel = models.CharField(max_length=20, null=True, blank=True)
    Flag = models.CharField(max_length=20, null=True, blank=True)
    NoteID = models.IntegerField(null=True, blank=True)
    NoteText = models.TextField(max_length=1000, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_noteitem'


class ServicingContacts(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'activity_servicingcontacts'


class AccountServicingContactItem(models.Model):
    ServicingContacts = models.ForeignKey(ServicingContacts, on_delete=models.CASCADE, null=True, blank=True)
    Code = models.CharField(max_length=10, null=True, blank=True)
    EmailAddress = models.CharField(max_length=120, null=True, blank=True)
    Extension = models.CharField(max_length=4, null=True, blank=True)
    Name = models.CharField(max_length=120, null=True, blank=True)
    ServicingRole = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_accountservicingcontactitem'


class WhoOwnerOption(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_whoowneroption'


class IndioSubmissionValue(models.Model):
    Activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    CarrierSubmissionID = models.IntegerField(null=True, blank=True)
    SubmissionID = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_indiosubmissionvalue'


class ActivityType(models.Model):
    ActivityCode = models.CharField(max_length=4)
    Description = models.CharField(max_length=2400, null=True, blank=True)
    Category = models.CharField(max_length=480, null=True, blank=True)
    PriorityCode = models.CharField(max_length=1, null=True, blank=True)
    Active = models.BooleanField(null=True, blank=True)
    IsClientVisible = models.BooleanField(null=True, blank=True)
    IsClientEditable = models.BooleanField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Activity Types"
        managed = False
        db_table = 'activity_activitytype'

    @property
    def list_record(self):
        return f"{self.ActivityCode} : {self.Description}"

    def __str__(self):
        return self.list_record


class JotformConfiguration(models.Model):
    FormTitle = models.CharField(max_length=120)
    FormID = models.CharField(max_length=120)
    AccountTypeCode = models.CharField(max_length=4, blank=True, null=True, choices=(('BROK', 'BROK'), ('CUST', 'CUST')))
    AccountIDJotformFieldName = models.CharField(max_length=60, null=True, blank=True)
    AccountIDType = models.CharField(max_length=60, null=True, blank=True, choices=(('BrokerID', 'BrokerID'), ('ClientID', 'ClientID')))
    AssociatedToJotformFieldName = models.CharField(max_length=60, null=True, blank=True)
    AssociatedToType = models.CharField(max_length=60, null=True, blank=True, choices=(('Account', 'Account'), ('Policy', 'Policy')))
    ActivityType = models.ForeignKey(ActivityType, on_delete=models.DO_NOTHING, null=True, blank=True)
    AccountNameJotformFieldName = models.CharField(max_length=30, null=True, blank=True)
    OwnerType = models.CharField(max_length=30, null=True, blank=True)
    OwnerCode = models.CharField(max_length=30, null=True, blank=True)
    Priority = models.CharField(max_length=10, null=True, blank=True)
    AgencyCode = models.CharField(max_length=4, blank=True, null=True)
    BranchCode = models.CharField(max_length=4, blank=True, null=True)
    AgencyCode = models.CharField(max_length=4, blank=True, null=True)
    BranchCode = models.CharField(max_length=4, blank=True, null=True)
    UserIDJotformFieldName = models.CharField(max_length=30, null=True, blank=True)
    EmailJotformFieldName = models.CharField(max_length=30, null=True, blank=True)
    IsMultiActivity = models.BooleanField(null=True, blank=True)
    MultiActivityField = models.CharField(max_length=30, null=True, blank=True)
    JotformSourceCode = models.TextField(null=True, blank=True)
    TemplateName = models.CharField(max_length=120, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.FormTitle} : {self.ActivityType} : {self.FormID}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'activity_jotformconfiguration'


class JotformTranslation(models.Model):
    JotformConfiguration = models.ForeignKey(JotformConfiguration, on_delete=models.CASCADE)
    Model = models.CharField(max_length=30, null=True, blank=True)
    Field = models.CharField(max_length=30, null=True, blank=True)
    JotformFieldID = models.CharField(max_length=30, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.JotformConfiguration} : {self.Model}: {self.Field}: {self.JotformFieldID}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'activity_jotformtranslation'


class ActivityCode(models.Model):
    Code = models.CharField(max_length=4)
    Description = models.CharField(max_length=60)
    IsActive = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_activitycode'


class BasicSetting(models.Model):
    ActivityCode = models.ForeignKey(ActivityCode, on_delete=models.CASCADE)
    ClosedStatusCode = models.CharField(max_length=4, blank=True, null=True)
    ClosedWithOpenTasks = models.BooleanField(null=True, blank=True)
    EmailIntegrationCode = models.CharField(max_length=30, blank=True, null=True)
    HiddenActivity = models.BooleanField(null=True, blank=True)
    ManualClosedStatusCode = models.CharField(max_length=1, blank=True, null=True)
    ManualUnsuccessfulReason = models.CharField(max_length=120,null=True, blank=True)
    OrderNumber = models.IntegerField(null=True, blank=True)
    OwnerTypeCode = models.CharField(max_length=10, blank=True, null=True)
    PriorityCode = models.CharField(max_length=10, blank=True, null=True)
    SpecificOwnerCode = models.CharField(max_length=10, blank=True, null=True)
    StartActivityDays = models.IntegerField(null=True, blank=True)
    UnsuccessfulReason = models.CharField(max_length=120,null=True, blank=True)
    ShowIndioDetail = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_basicsetting'


class DefaultActivityAs(models.Model):
    BasicSetting = models.ForeignKey(BasicSetting, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, blank=True, null=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'activity_defaultactivityas'


class StatementFormat(models.Model):
    Format = models.CharField(max_length=30, blank=True, null=True)
    FileExtension = models.CharField(max_length=4, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.Format}: {self.FileExtension}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Statement Formats"
        managed = False
        db_table = 'activity_statementformat'


class CompanyMapping(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True, related_name='ActivityCompanyMapping')
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True, related_name='ActivityBrokerMapping')
    Format = models.ForeignKey(StatementFormat, on_delete=models.CASCADE)

    @property
    def list_record(self):
        return f"{self.Company}: {self.Format}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Company Mappings"
        managed = False
        db_table = 'activity_companymapping'


class DefaultMappingValues(models.Model):
    Value = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.Value}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Default Mapping Values"
        managed = False
        db_table = 'activity_defaultmappingvalues'


class MappingValue(models.Model):
    CompanyMapping = models.ForeignKey(CompanyMapping, on_delete=models.CASCADE)
    FromValue = models.CharField(max_length=30, blank=True, null=True)
    ToValue = models.ForeignKey(DefaultMappingValues, on_delete=models.CASCADE, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.CompanyMapping}: {self.FromValue}: {self.ToValue}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Mapping Values"
        managed = False
        db_table = 'activity_mappingvalue'


class MappingRule(models.Model):
    CompanyMapping = models.ForeignKey(CompanyMapping, on_delete=models.CASCADE)
    Field = models.CharField(max_length=30, blank=True, null=True)
    Rule = models.CharField(max_length=120, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.CompanyMapping}: {self.Field}: {self.Rule}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Mapping Rules"
        managed = False
        db_table = 'activity_mappingrule'


class PolicyActivity(models.Model):
    ActivityCode = models.CharField(max_length=10, null=True, blank=True)
    PolicyNumber = models.CharField(max_length=60, null=True, blank=True)
    RenewalPolicyNumber = models.CharField(max_length=60, null=True, blank=True)
    LineType = models.CharField(max_length=12, null=True, blank=True)
    PolicyType = models.CharField(max_length=30, null=True, blank=True)
    EffectiveDate = models.DateField(null=True, blank=True)
    ExpirationDate = models.DateField(null=True, blank=True)
    Premium = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    RenewalPremium = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CommissionRate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CommissionAmount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    BillingType = models.CharField(max_length=30, null=True, blank=True)
    ClientName = models.CharField(max_length=120, null=True, blank=True)
    TransactionType = models.CharField(max_length=60, null=True, blank=True)
    Status = models.CharField(max_length=30, null=True, blank=True)
    TransactionDate = models.DateField(null=True, blank=True)
    TransactionAmount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    AgencyCode = models.CharField(max_length=30, blank=True, null=True)
    ProcessDate = models.DateField(null=True, blank=True)
    ClientID = models.IntegerField(null=True, blank=True)
    PolicyID = models.IntegerField(null=True, blank=True)
    Policy = models.ForeignKey(Policy, on_delete=models.CASCADE, null=True, blank=True)
    Client = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, blank=True)
    ActionType = models.CharField(max_length=60, null=True, blank=True)
    PPELookup = models.CharField(max_length=12, null=True, blank=True)
    ICOLookup = models.CharField(max_length=12, null=True, blank=True)
    ImportMessage = models.CharField(max_length=240, null=True, blank=True)
    ImportStatus = models.CharField(max_length=120, null=True, blank=True)
    ActivityID = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'activity_policyactivity'


class TransactionType(models.Model):
    FromValue = models.CharField(max_length=60)
    ToValue = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.FromValue}: {self.ToValue}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Transaction Types"
        managed = False
        db_table = 'activity_transactiontype'

class ConciergeRequest(models.Model):
    agency = models.ForeignKey(Affiliate, on_delete=models.SET_NULL, null=True, blank=True)
    agency_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    agency_contact_email = models.EmailField()

    QUESTION_TYPE_CHOICES = [
        ('Duplicate Account/Policy Merge Request', 'Duplicate Account/Policy Merge Request'),
        ('Billing/Commission Question', 'Billing/Commission Question'),
        ('Commercial Lines Markets/Placement Question', 'Commercial Lines Markets/Placement Question'),
        ('Carrier/Agency Code or User ID Request', 'Carrier/Agency Code or User ID Request'),
        ('Licensing Request or Update', 'Licensing Request or Update'),
        ('Personal Lines Markets/Placement Question', 'Personal Lines Markets/Placement Question'),
        ('ARC Technical Assistance', 'ARC Technical Assistance'),
    ]
    question_type = models.CharField(max_length=100, choices=QUESTION_TYPE_CHOICES)

    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=django.utils.timezone.now, null=True, blank=True)

    client_name = models.CharField(max_length=200, blank=True, null=True)
    account_lookup_code = models.CharField(max_length=100, blank=True, null=True)
    has_similar = models.CharField(max_length=10, blank=True, null=True)
    similar_client_name = models.CharField(max_length=200, blank=True, null=True)
    similar_account_lookup_code = models.CharField(max_length=100, blank=True, null=True)
    issue_description = models.TextField(blank=True, null=True)

    billing_question_type = models.CharField(max_length=100, blank=True, null=True)
    account_name = models.CharField(max_length=200, blank=True, null=True)
    policy_number = models.CharField(max_length=100, blank=True, null=True)
    effective_date = models.DateField(blank=True, null=True)
    carrier_name = models.CharField(max_length=100, blank=True, null=True)
    billing_issue_details = models.TextField(blank=True, null=True)
    ach_answered = models.CharField(max_length=10, blank=True, null=True)
    ach_issue_details = models.TextField(blank=True, null=True)

    marketing_lead_question = models.CharField(max_length=10, blank=True, null=True)
    marketing_topics = models.JSONField(blank=True, null=True)
    marketing_question = models.TextField(blank=True, null=True)
    additional_marketing_lead_question = models.CharField(max_length=10, blank=True, null=True)
    additional_marketing_question = models.TextField(blank=True, null=True)

    password_assistance_type = models.CharField(max_length=100, blank=True, null=True)
    password_reset_tried = models.CharField(max_length=10, blank=True, null=True)
    carrier_name_password = models.CharField(max_length=100, blank=True, null=True)
    password_assistance_first_name = models.CharField(max_length=50, blank=True, null=True)
    password_assistance_last_name = models.CharField(max_length=50, blank=True, null=True)
    carrier_user_id = models.CharField(max_length=100, blank=True, null=True)
    pasword_reset_first_name = models.CharField(max_length=50, blank=True, null=True)
    pasword_reset_last_name = models.CharField(max_length=50, blank=True, null=True)
    requested_email = models.EmailField(blank=True, null=True)
    password_additional_info = models.TextField(blank=True, null=True)
    new_user_carrier_name = models.CharField(max_length=100, blank=True, null=True)
    new_user_first_name = models.CharField(max_length=50, blank=True, null=True)
    new_user_last_name = models.CharField(max_length=50, blank=True, null=True)
    new_user_email = models.EmailField(blank=True, null=True)
    new_user_additional_info = models.TextField(blank=True, null=True)

    state_license = models.CharField(max_length=50, blank=True, null=True)
    license_upload_needed = models.CharField(max_length=10, blank=True, null=True)
    license_question = models.TextField(blank=True, null=True)

    request_details = models.TextField(blank=True, null=True)
    request_upload_option = models.CharField(max_length=10, blank=True, null=True)

    other_affiliate_requests = models.TextField(blank=True, null=True)
    other_upload_option = models.CharField(max_length=10, null=True, blank=True)
    activity = models.ForeignKey(Activity, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.agency_name} - {self.question_type} ({self.created_at.strftime('%Y-%m-%d')})"

    class Meta:
        managed = False
        db_table = 'activity_conciergerequest'
    

class ConciergeFormConfig(models.Model):
    question_type = models.CharField(max_length=255, unique=True)
    activity_code = models.CharField(max_length=50, blank=True, null=True)
    who_owner_code = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    type = models.CharField(max_length=100, blank=True, null=True, help_text="Optional category or label")
    is_active = models.BooleanField(default=True, help_text="Enable or disable this question type")

    class Meta:
        verbose_name = "Concierge Form Configuration"
        verbose_name_plural = "Concierge Form Configurations"
        ordering = ["question_type"]
        managed = False
        db_table = 'activity_conciergeformconfig'

    def __str__(self):
        return self.question_type


class PLAffiliateFormConfig(models.Model):
    coverage_type = models.CharField(max_length=255, unique=True, help_text="Example: Homeowners, Personal Auto, Both Home and Personal Auto, or Default")
    activity_code = models.CharField(max_length=50, blank=True, null=True)
    who_owner_code = models.CharField(max_length=50, blank=True, null=True)
    owner_type = models.CharField(max_length=100, blank=True, null=True, help_text="Employee or WorkGroup")
    is_active = models.BooleanField(default=True, help_text="Enable or disable this coverage configuration")

    class Meta:
        verbose_name = "PL Affiliate Form Configuration"
        verbose_name_plural = "PL Affiliate Form Configurations"
        ordering = ["coverage_type"]
        managed = False
        db_table = 'activity_plaffiliateformconfig'

    def __str__(self):
        return self.coverage_type


class PLAffiliateSubmission(models.Model):
    agency = models.ForeignKey(Affiliate, on_delete=models.SET_NULL, null=True, blank=True)
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    activity = models.ForeignKey(Activity, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=django.utils.timezone.now, null=True, blank=True)
    is_draft = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"PL Affiliate Submission #{self.pk}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatesubmission'


class PLAffiliateRequestorSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='requestor')
    affiliate = models.ForeignKey(Affiliate, on_delete=models.SET_NULL, null=True, blank=True)
    affiliate_org_name = models.CharField(max_length=255, blank=True, null=True)
    affiliate_contact_first = models.CharField(max_length=255, blank=True, null=True)
    affiliate_contact_last = models.CharField(max_length=255, blank=True, null=True)
    affiliate_email = models.EmailField(blank=True, null=True)
    affiliate_phone = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate Requestor for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliaterequestorsection'


class PLAffiliateCoverageSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='coverage')
    coverage_type = models.CharField(max_length=255, blank=True, null=True)
    ho_effective_date = models.DateField(blank=True, null=True)
    auto_effective_date = models.DateField(blank=True, null=True)
    insured_first_name = models.CharField(max_length=255, blank=True, null=True)
    insured_last_name = models.CharField(max_length=255, blank=True, null=True)
    insured_email = models.EmailField(blank=True, null=True)
    insured_phone = models.CharField(max_length=255, blank=True, null=True)
    insured_dob = models.DateField(blank=True, null=True)
    insured_occupation = models.CharField(max_length=255, blank=True, null=True)
    insured_employer = models.CharField(max_length=255, blank=True, null=True)
    insured_marital_status = models.CharField(max_length=255, blank=True, null=True)
    spouse_first_name = models.CharField(max_length=255, blank=True, null=True)
    spouse_last_name = models.CharField(max_length=255, blank=True, null=True)
    spouse_dob = models.DateField(blank=True, null=True)
    spouse_occupation = models.CharField(max_length=255, blank=True, null=True)
    spouse_employer = models.CharField(max_length=255, blank=True, null=True)
    other_residents = models.CharField(max_length=255, blank=True, null=True)
    num_residents = models.CharField(max_length=255, blank=True, null=True)
    physical_addr1 = models.CharField(max_length=255, blank=True, null=True)
    physical_addr2 = models.CharField(max_length=255, blank=True, null=True)
    physical_city = models.CharField(max_length=255, blank=True, null=True)
    physical_state = models.CharField(max_length=255, blank=True, null=True)
    physical_zip = models.CharField(max_length=255, blank=True, null=True)
    same_mailing_address = models.CharField(max_length=255, blank=True, null=True)
    mailing_addr1 = models.CharField(max_length=255, blank=True, null=True)
    mailing_addr2 = models.CharField(max_length=255, blank=True, null=True)
    mailing_city = models.CharField(max_length=255, blank=True, null=True)
    mailing_state = models.CharField(max_length=255, blank=True, null=True)
    mailing_zip = models.CharField(max_length=255, blank=True, null=True)
    new_home_purchase = models.CharField(max_length=255, blank=True, null=True)
    purchase_date = models.DateField(blank=True, null=True)
    prior_addr1 = models.CharField(max_length=255, blank=True, null=True)
    prior_addr2 = models.CharField(max_length=255, blank=True, null=True)
    prior_city = models.CharField(max_length=255, blank=True, null=True)
    prior_state = models.CharField(max_length=255, blank=True, null=True)
    prior_zip = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate Coverage for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatecoveragesection'


class PLAffiliateHomeownersSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='homeowners')
    home_type = models.CharField(max_length=255, blank=True, null=True)
    num_units = models.CharField(max_length=255, blank=True, null=True)
    occupancy_type = models.CharField(max_length=255, blank=True, null=True)
    num_rental_properties = models.CharField(max_length=255, blank=True, null=True)
    min_rental_length = models.CharField(max_length=255, blank=True, null=True)
    avg_monthly_rent = models.CharField(max_length=255, blank=True, null=True)
    property_mgmt_company = models.CharField(max_length=255, blank=True, null=True)
    tenants_renters_insurance = models.CharField(max_length=255, blank=True, null=True)
    home_on_slope = models.CharField(max_length=255, blank=True, null=True)
    home_llc_trust = models.CharField(max_length=255, blank=True, null=True)
    llc_trust_name = models.CharField(max_length=255, blank=True, null=True)
    residential_farming = models.CharField(max_length=255, blank=True, null=True)
    self_employed_home = models.CharField(max_length=255, blank=True, null=True)
    wood_pellet_stove = models.CharField(max_length=255, blank=True, null=True)
    has_hoa = models.CharField(max_length=255, blank=True, null=True)
    bankruptcy_foreclosure = models.CharField(max_length=255, blank=True, null=True)
    prior_claims = models.CharField(max_length=255, blank=True, null=True)
    claim_details = models.TextField(blank=True, null=True)
    has_current_insurance = models.CharField(max_length=255, blank=True, null=True)
    current_insurer = models.CharField(max_length=255, blank=True, null=True)
    coverage_lapse = models.CharField(max_length=255, blank=True, null=True)
    last_coverage_date = models.DateField(blank=True, null=True)
    lapse_reason = models.CharField(max_length=255, blank=True, null=True)
    insurance_rejected = models.CharField(max_length=255, blank=True, null=True)
    rejection_reason = models.CharField(max_length=255, blank=True, null=True)
    wildfire_risk = models.CharField(max_length=255, blank=True, null=True)
    enclosed_eaves = models.CharField(max_length=255, blank=True, null=True)
    combustible_materials = models.CharField(max_length=255, blank=True, null=True)
    deck_combustibles = models.CharField(max_length=255, blank=True, null=True)
    gutter_covers = models.CharField(max_length=255, blank=True, null=True)
    vent_screens = models.CharField(max_length=255, blank=True, null=True)
    roof_debris_free = models.CharField(max_length=255, blank=True, null=True)
    firewise_community = models.CharField(max_length=255, blank=True, null=True)
    year_built = models.CharField(max_length=255, blank=True, null=True)
    dwelling_amount = models.CharField(max_length=255, blank=True, null=True)
    additional_structures = models.CharField(max_length=255, blank=True, null=True)
    other_structure_type = models.CharField(max_length=255, blank=True, null=True)
    other_structures_amount = models.CharField(max_length=255, blank=True, null=True)
    personal_property_amount = models.CharField(max_length=255, blank=True, null=True)
    loss_of_use_selection = models.CharField(max_length=255, blank=True, null=True)
    loss_of_use_amount = models.CharField(max_length=255, blank=True, null=True)
    liability_coverage = models.CharField(max_length=255, blank=True, null=True)
    medical_payment = models.CharField(max_length=255, blank=True, null=True)
    deductible = models.CharField(max_length=255, blank=True, null=True)
    roof_type = models.CharField(max_length=255, blank=True, null=True)
    electrical_type = models.CharField(max_length=255, blank=True, null=True)
    solar_panels = models.CharField(max_length=255, blank=True, null=True)
    solar_ownership = models.CharField(max_length=255, blank=True, null=True)
    heating_type = models.CharField(max_length=255, blank=True, null=True)
    plumbing_type = models.CharField(max_length=255, blank=True, null=True)
    recent_updates = models.JSONField(blank=True, null=True)
    heating_update_year = models.CharField(max_length=255, blank=True, null=True)
    plumbing_update_year = models.CharField(max_length=255, blank=True, null=True)
    electrical_update_year = models.CharField(max_length=255, blank=True, null=True)
    update_percentage = models.CharField(max_length=255, blank=True, null=True)
    roof_update_year = models.CharField(max_length=255, blank=True, null=True)
    home_sqft = models.CharField(max_length=255, blank=True, null=True)
    construction_type = models.CharField(max_length=255, blank=True, null=True)
    foundation_type = models.CharField(max_length=255, blank=True, null=True)
    num_stories = models.CharField(max_length=255, blank=True, null=True)
    exterior_type = models.CharField(max_length=255, blank=True, null=True)
    num_baths = models.CharField(max_length=255, blank=True, null=True)
    patio_deck = models.CharField(max_length=255, blank=True, null=True)
    deck_sqft = models.CharField(max_length=255, blank=True, null=True)
    patio_sqft = models.CharField(max_length=255, blank=True, null=True)
    fire_hydrant_distance = models.CharField(max_length=255, blank=True, null=True)
    fire_dept_distance = models.CharField(max_length=255, blank=True, null=True)
    protection_class = models.CharField(max_length=255, blank=True, null=True)
    num_fireplaces = models.CharField(max_length=255, blank=True, null=True)
    attached_garage = models.CharField(max_length=255, blank=True, null=True)
    num_car_spaces = models.CharField(max_length=255, blank=True, null=True)
    has_pool = models.CharField(max_length=255, blank=True, null=True)
    pool_fenced = models.CharField(max_length=255, blank=True, null=True)
    pool_diving_slide = models.CharField(max_length=255, blank=True, null=True)
    pool_deep = models.CharField(max_length=255, blank=True, null=True)
    central_ac = models.CharField(max_length=255, blank=True, null=True)
    eq_retrofitted = models.CharField(max_length=255, blank=True, null=True)
    earthquake_coverage = models.CharField(max_length=255, blank=True, null=True)
    additional_coverages = models.JSONField(blank=True, null=True)
    safety_features = models.JSONField(blank=True, null=True)
    central_monitoring = models.JSONField(blank=True, null=True)
    alarm_certificate = models.CharField(max_length=255, blank=True, null=True)
    alarm_certificate_upload = models.JSONField(blank=True, null=True)
    animals_on_property = models.CharField(max_length=255, blank=True, null=True)
    animal_types = models.JSONField(blank=True, null=True)
    dog_info = models.CharField(max_length=255, blank=True, null=True)
    animals_personal_use = models.CharField(max_length=255, blank=True, null=True)
    hooved_animals_details = models.TextField(blank=True, null=True)
    has_lender = models.CharField(max_length=255, blank=True, null=True)
    bank_request_uploaded = models.CharField(max_length=255, blank=True, null=True)
    bank_file_upload = models.JSONField(blank=True, null=True)
    bank_name = models.CharField(max_length=255, blank=True, null=True)
    loan_number = models.CharField(max_length=255, blank=True, null=True)
    bank_addr1 = models.CharField(max_length=255, blank=True, null=True)
    bank_addr2 = models.CharField(max_length=255, blank=True, null=True)
    bank_city = models.CharField(max_length=255, blank=True, null=True)
    bank_state = models.CharField(max_length=255, blank=True, null=True)
    bank_zip = models.CharField(max_length=255, blank=True, null=True)
    additional_loan_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate Homeowners for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatehomeownerssection'


class PLAffiliatePersonalAutoSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='personalauto')
    bodily_injury_limits = models.CharField(max_length=255, blank=True, null=True)
    um_uim_limits = models.CharField(max_length=255, blank=True, null=True)
    medical_payments_limit = models.CharField(max_length=255, blank=True, null=True)
    property_damage_limit = models.CharField(max_length=255, blank=True, null=True)
    rental_car_coverage = models.CharField(max_length=255, blank=True, null=True)
    towing_coverage = models.CharField(max_length=255, blank=True, null=True)
    full_glass_coverage = models.CharField(max_length=255, blank=True, null=True)
    collision_deductible_waiver = models.CharField(max_length=255, blank=True, null=True)
    has_current_auto_insurance = models.CharField(max_length=255, blank=True, null=True)
    current_auto_insurer = models.CharField(max_length=255, blank=True, null=True)
    time_with_current_insurer = models.CharField(max_length=255, blank=True, null=True)
    current_policy_expiration = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate PersonalAuto for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatepersonalautosection'


class PLAffiliateDriverSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='driver')
    driver1_name = models.CharField(max_length=255, blank=True, null=True)
    driver1_dob = models.DateField(blank=True, null=True)
    driver1_state_licensed = models.CharField(max_length=255, blank=True, null=True)
    driver1_license_number = models.CharField(max_length=255, blank=True, null=True)
    driver1_us_licensed_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_sex = models.CharField(max_length=255, blank=True, null=True)
    driver1_marital_status = models.CharField(max_length=255, blank=True, null=True)
    driver1_college_degree = models.CharField(max_length=255, blank=True, null=True)
    driver1_employment_status = models.CharField(max_length=255, blank=True, null=True)
    driver1_occupation = models.CharField(max_length=255, blank=True, null=True)
    driver1_employer = models.CharField(max_length=255, blank=True, null=True)
    driver1_college_name = models.CharField(max_length=255, blank=True, null=True)
    driver1_gpa_3_0 = models.CharField(max_length=255, blank=True, null=True)
    driver1_suspended = models.CharField(max_length=255, blank=True, null=True)
    driver1_violations_3yr = models.CharField(max_length=255, blank=True, null=True)
    driver1_major_violations_10yr = models.CharField(max_length=255, blank=True, null=True)
    driver1_accidents_5yr = models.CharField(max_length=255, blank=True, null=True)
    driver1_bodily_injury = models.CharField(max_length=255, blank=True, null=True)
    driver1_police_report = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation1_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation1_type = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation2_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation2_type = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation3_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation3_type = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation4_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation4_type = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation5_date = models.CharField(max_length=255, blank=True, null=True)
    driver1_violation5_type = models.CharField(max_length=255, blank=True, null=True)
    driver1_additional_violation_details = models.TextField(blank=True, null=True)
    has_additional_driver1 = models.CharField(max_length=255, blank=True, null=True)
    driver2_name = models.CharField(max_length=255, blank=True, null=True)
    driver2_dob = models.DateField(blank=True, null=True)
    driver2_state_licensed = models.CharField(max_length=255, blank=True, null=True)
    driver2_license_number = models.CharField(max_length=255, blank=True, null=True)
    driver2_us_licensed_date = models.CharField(max_length=255, blank=True, null=True)
    driver2_sex = models.CharField(max_length=255, blank=True, null=True)
    driver2_marital_status = models.CharField(max_length=255, blank=True, null=True)
    driver2_college_degree = models.CharField(max_length=255, blank=True, null=True)
    driver2_employment_status = models.CharField(max_length=255, blank=True, null=True)
    driver2_occupation = models.CharField(max_length=255, blank=True, null=True)
    driver2_employer = models.TextField(blank=True, null=True)
    driver2_college_name = models.CharField(max_length=255, blank=True, null=True)
    driver2_gpa_3_0 = models.CharField(max_length=255, blank=True, null=True)
    driver2_suspended = models.CharField(max_length=255, blank=True, null=True)
    driver2_violations_3yr = models.CharField(max_length=255, blank=True, null=True)
    driver2_major_violations_10yr = models.CharField(max_length=255, blank=True, null=True)
    driver2_accidents_5yr = models.CharField(max_length=255, blank=True, null=True)
    driver2_bodily_injury = models.CharField(max_length=255, blank=True, null=True)
    driver2_police_report = models.CharField(max_length=255, blank=True, null=True)
    has_additional_driver2 = models.CharField(max_length=255, blank=True, null=True)
    driver3_name = models.CharField(max_length=255, blank=True, null=True)
    driver3_dob = models.DateField(blank=True, null=True)
    driver3_state_licensed = models.CharField(max_length=255, blank=True, null=True)
    driver3_license_number = models.CharField(max_length=255, blank=True, null=True)
    driver3_us_licensed_date = models.CharField(max_length=255, blank=True, null=True)
    driver3_sex = models.CharField(max_length=255, blank=True, null=True)
    driver3_marital_status = models.CharField(max_length=255, blank=True, null=True)
    driver3_college_degree = models.CharField(max_length=255, blank=True, null=True)
    driver3_employment_status = models.CharField(max_length=255, blank=True, null=True)
    driver3_occupation = models.CharField(max_length=255, blank=True, null=True)
    driver3_employer = models.TextField(blank=True, null=True)
    driver3_college_name = models.CharField(max_length=255, blank=True, null=True)
    driver3_gpa_3_0 = models.CharField(max_length=255, blank=True, null=True)
    driver3_suspended = models.CharField(max_length=255, blank=True, null=True)
    driver3_violations_3yr = models.CharField(max_length=255, blank=True, null=True)
    driver3_major_violations_10yr = models.CharField(max_length=255, blank=True, null=True)
    driver3_accidents_5yr = models.CharField(max_length=255, blank=True, null=True)
    driver3_bodily_injury = models.CharField(max_length=255, blank=True, null=True)
    driver3_police_report = models.CharField(max_length=255, blank=True, null=True)
    has_additional_driver3 = models.CharField(max_length=255, blank=True, null=True)
    driver4_name = models.CharField(max_length=255, blank=True, null=True)
    driver4_dob = models.DateField(blank=True, null=True)
    driver4_state_licensed = models.CharField(max_length=255, blank=True, null=True)
    driver4_license_number = models.CharField(max_length=255, blank=True, null=True)
    driver4_us_licensed_date = models.CharField(max_length=255, blank=True, null=True)
    driver4_sex = models.CharField(max_length=255, blank=True, null=True)
    driver4_marital_status = models.CharField(max_length=255, blank=True, null=True)
    driver4_college_degree = models.CharField(max_length=255, blank=True, null=True)
    driver4_employment_status = models.CharField(max_length=255, blank=True, null=True)
    driver4_occupation = models.CharField(max_length=255, blank=True, null=True)
    driver4_employer = models.TextField(blank=True, null=True)
    driver4_college_name = models.CharField(max_length=255, blank=True, null=True)
    driver4_gpa_3_0 = models.CharField(max_length=255, blank=True, null=True)
    driver4_suspended = models.CharField(max_length=255, blank=True, null=True)
    driver4_violations_3yr = models.CharField(max_length=255, blank=True, null=True)
    driver4_major_violations_10yr = models.CharField(max_length=255, blank=True, null=True)
    driver4_accidents_5yr = models.CharField(max_length=255, blank=True, null=True)
    driver4_bodily_injury = models.CharField(max_length=255, blank=True, null=True)
    driver4_police_report = models.CharField(max_length=255, blank=True, null=True)
    has_additional_driver4 = models.CharField(max_length=255, blank=True, null=True)
    driver5_name = models.CharField(max_length=255, blank=True, null=True)
    driver5_dob = models.DateField(blank=True, null=True)
    driver5_state_licensed = models.CharField(max_length=255, blank=True, null=True)
    driver5_license_number = models.CharField(max_length=255, blank=True, null=True)
    driver5_us_licensed_date = models.CharField(max_length=255, blank=True, null=True)
    driver5_sex = models.CharField(max_length=255, blank=True, null=True)
    driver5_marital_status = models.CharField(max_length=255, blank=True, null=True)
    driver5_college_degree = models.CharField(max_length=255, blank=True, null=True)
    driver5_employment_status = models.CharField(max_length=255, blank=True, null=True)
    driver5_occupation = models.CharField(max_length=255, blank=True, null=True)
    driver5_employer = models.CharField(max_length=255, blank=True, null=True)
    driver5_college_name = models.CharField(max_length=255, blank=True, null=True)
    driver5_gpa_3_0 = models.CharField(max_length=255, blank=True, null=True)
    driver5_suspended = models.CharField(max_length=255, blank=True, null=True)
    driver5_violations_3yr = models.CharField(max_length=255, blank=True, null=True)
    driver5_major_violations_10yr = models.CharField(max_length=255, blank=True, null=True)
    driver5_accidents_5yr = models.CharField(max_length=255, blank=True, null=True)
    driver5_bodily_injury = models.CharField(max_length=255, blank=True, null=True)
    driver5_police_report = models.CharField(max_length=255, blank=True, null=True)
    additional_driver_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate Driver for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatedriversection'


class PLAffiliateVehicleSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='vehicle')
    vehicle1_year = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_make = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_vin = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_purchase_date = models.DateField(blank=True, null=True)
    vehicle1_primary_driver = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_use_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_same = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_addr1 = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_addr2 = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_city = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_state = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_garaging_zip = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_annual_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_business_use = models.JSONField(blank=True, null=True)
    vehicle1_business_use_explanation = models.TextField(blank=True, null=True)
    vehicle1_comp_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_coll_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_comp_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_coll_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle1_deductible_options = models.TextField(blank=True, null=True)
    has_additional_vehicles = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_year = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_make = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_vin = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_purchase_date = models.DateField(blank=True, null=True)
    vehicle2_primary_driver = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_same = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_addr1 = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_addr2 = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_city = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_state = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_garaging_zip = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_annual_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_use_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_comp_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_coll_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_comp_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_coll_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_deductible_options = models.TextField(blank=True, null=True)
    vehicle2_business_use_check = models.JSONField(blank=True, null=True)
    vehicle2_business_use = models.CharField(max_length=255, blank=True, null=True)
    vehicle2_business_use_explanation = models.TextField(blank=True, null=True)
    vehicle3_year = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_make = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_vin = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_purchase_date = models.DateField(blank=True, null=True)
    vehicle3_primary_driver = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_same = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_addr1 = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_addr2 = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_city = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_state = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_garaging_zip = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_annual_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_use_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_comp_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_coll_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_comp_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_coll_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_deductible_options = models.TextField(blank=True, null=True)
    vehicle3_business_use_check = models.JSONField(blank=True, null=True)
    vehicle3_business_use = models.CharField(max_length=255, blank=True, null=True)
    vehicle3_business_use_explanation = models.TextField(blank=True, null=True)
    vehicle4_year = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_make = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_vin = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_purchase_date = models.DateField(blank=True, null=True)
    vehicle4_primary_driver = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_same = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_addr1 = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_addr2 = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_city = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_state = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_garaging_zip = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_annual_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_use_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_comp_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_comp_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_coll_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_coll_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_deductible_options = models.TextField(blank=True, null=True)
    vehicle4_business_use_check = models.JSONField(blank=True, null=True)
    vehicle4_business_use = models.CharField(max_length=255, blank=True, null=True)
    vehicle4_business_use_explanation = models.TextField(blank=True, null=True)
    vehicle5_year = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_make = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_vin = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_purchase_date = models.DateField(blank=True, null=True)
    vehicle5_primary_driver = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_same = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_addr1 = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_addr2 = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_city = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_state = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_garaging_zip = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_annual_mileage = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_use_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_comp_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_coll_requested = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_comp_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_coll_deductible = models.CharField(max_length=255, blank=True, null=True)
    vehicle5_business_use_check = models.JSONField(blank=True, null=True)
    vehicle5_business_use_explanation = models.TextField(blank=True, null=True)
    has_additional_vehicles_v5 = models.CharField(max_length=255, blank=True, null=True)
    additional_vehicles_list = models.TextField(blank=True, null=True)
    uber_lyft_usage = models.CharField(max_length=255, blank=True, null=True)
    uber_lyft_explanation = models.TextField(blank=True, null=True)
    delivery_usage = models.CharField(max_length=255, blank=True, null=True)
    delivery_explanation = models.TextField(blank=True, null=True)
    existing_damage = models.CharField(max_length=255, blank=True, null=True)
    existing_damage_explanation = models.TextField(blank=True, null=True)
    modified_vehicle = models.CharField(max_length=255, blank=True, null=True)
    modified_vehicle_explanation = models.TextField(blank=True, null=True)
    sole_registration = models.CharField(max_length=255, blank=True, null=True)
    sole_registration_explanation = models.TextField(blank=True, null=True)
    deductible_options_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate Vehicle for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliatevehiclesection'


class PLAffiliateAdditionalInfoSection(models.Model):
    submission = models.OneToOneField(PLAffiliateSubmission, on_delete=models.CASCADE, related_name='additionalinfo')
    additional_info_type = models.CharField(max_length=255, blank=True, null=True)
    additional_notes = models.TextField(blank=True, null=True)
    additional_attachments = models.JSONField(blank=True, null=True)
    extra_coverage_type = models.JSONField(blank=True, null=True)
    scheduled_property_details = models.TextField(blank=True, null=True)
    watercraft_details = models.TextField(blank=True, null=True)
    rv_details = models.TextField(blank=True, null=True)
    aircraft_details = models.TextField(blank=True, null=True)
    at_fault_accidents = models.CharField(max_length=255, blank=True, null=True)
    accident1_date = models.CharField(max_length=255, blank=True, null=True)
    accident1_description = models.CharField(max_length=255, blank=True, null=True)
    accident1_amount = models.CharField(max_length=255, blank=True, null=True)
    accident2_date = models.CharField(max_length=255, blank=True, null=True)
    accident2_description = models.CharField(max_length=255, blank=True, null=True)
    accident2_amount = models.CharField(max_length=255, blank=True, null=True)
    accident_additional_details = models.TextField(blank=True, null=True)
    form_submission_id = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"PL Affiliate AdditionalInfo for #{self.submission_id}"

    class Meta:
        managed = False
        db_table = 'activity_plaffiliateadditionalinfosection'
