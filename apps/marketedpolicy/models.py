from django.utils import timezone
from django.db import models
from apps.client.models import Client
from apps.company.models import Company
from apps.broker.models import Broker
from apps.broker.models import Broker as Affiliate
from apps.activity.models import Activity
from django.contrib.postgres.fields import ArrayField


class MarketedPolicy(models.Model):
    AgencyCode = models.CharField(max_length=4, null=True, blank=True)
    BranchCode = models.CharField(max_length=4, null=True, blank=True)
    ClientID = models.IntegerField(null=True, blank=True)
    DepartmentCode = models.CharField(max_length=4, null=True, blank=True)
    EffectiveDate = models.DateField(null=True, blank=True)
    ExpirationDate = models.DateField(null=True, blank=True)
    MarketedPolicyID = models.IntegerField()
    Name = models.CharField(max_length=120, null=True, blank=True)
    Source = models.CharField(max_length=120, null=True, blank=True)
    Timestamp = models.DateTimeField(default=timezone.now)
    TypeOfBusiness = models.CharField(max_length=60, null=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_marketedpolicy'


class CarrierSubmission(models.Model):
    CarrierSubmissionDescription = models.TextField(null=True, blank=True)
    CarrierSubmissionID = models.IntegerField(null=True, blank=True)
    MarketedPolicyID = models.IntegerField(null=True, blank=True)
    RequestedTotalCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    RequestedTotalPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    SubmissionStatus = models.CharField(max_length=120, blank=True, null=True)
    Timestamp = models.DateTimeField(null=True, blank=True)
    IsReadOnly = models.BooleanField(null=True, blank=True)
    MarketedPolicy = models.ForeignKey(MarketedPolicy, on_delete=models.CASCADE, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_carriersubmission'


class CarrierResponse(models.Model):
    CarrierSubmission = models.ForeignKey(CarrierSubmission, on_delete=models.CASCADE, blank=True, null=True)
    CarrierSubmissionID = models.IntegerField(null=True, blank=True)
    IsReadOnly = models.BooleanField(null=True, blank=True)
    IssuingCompany = models.CharField(max_length=300, null=True, blank=True)
    PPEType = models.CharField(max_length=2, null=True, blank=True)
    PremiumPayable = models.CharField(max_length=120, null=True, blank=True)
    RequestedTotalCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    RequestedTotalPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ResponseTotalCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ResponseTotalPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    Timestamp = models.DateTimeField(null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_carrierresponse'


class AttachmentItems(models.Model):
    MarketedPolicy = models.ForeignKey(MarketedPolicy, on_delete=models.CASCADE, null=True, blank=True)
    CarrierSubmission = models.ForeignKey(CarrierSubmission, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_attachmentitems'


class MarketingLineItems(models.Model):
    MarketedPolicy = models.ForeignKey(MarketedPolicy, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_marketinglineitems'


class LineItems(models.Model):
    CarrierSubmission = models.ForeignKey(CarrierSubmission, on_delete=models.CASCADE, null=True, blank=True)
    CarrierResponse = models.ForeignKey(CarrierResponse, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_lineitems'


class LineItem(models.Model):
    MarketingLineItems = models.ForeignKey(MarketingLineItems, on_delete=models.CASCADE, null=True, blank=True)
    LineItems = models.ForeignKey(LineItems, on_delete=models.CASCADE, null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    ExistingLineID = models.IntegerField(null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    IssuingLocationCode = models.CharField(max_length=6, blank=True, null=True)
    LineStatusCode = models.CharField(max_length=6, blank=True, null=True)
    LineTypeCode = models.CharField(max_length=6, blank=True, null=True)
    MarketingLineID = models.IntegerField(null=True, blank=True)
    PrefillID = models.IntegerField(null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=6, blank=True, null=True)
    LineInformationLineID = models.IntegerField(null=True, blank=True)
    RisksInsured = models.CharField(max_length=300, null=True, blank=True)
    RisksInsuredDescription = models.TextField(null=True, blank=True)
    TotalEligible = models.CharField(max_length=30, blank=True, null=True)
    TotalEligibleDescription = models.TextField(null=True, blank=True)
    PlanOptionName = models.CharField(max_length=60, blank=True, null=True)
    SubmissionStatus = models.CharField(max_length=60, blank=True, null=True)
    Amount = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    Commission = models.DecimalField(null=True, blank=True, decimal_places=4, max_digits=14)
    CommissionTypeCode = models.CharField(max_length=1, blank=True, null=True)
    Percentage = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    Premium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    LineType = models.CharField(max_length=6, blank=True, null=True)
    ResponseCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ResponseCommissionTypeCode = models.CharField(max_length=1, blank=True, null=True)
    ResponsePercentage = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ResponsePremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    CarrierResponse = models.CharField(max_length=30, null=True, blank=True)
    RequestedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    RequestedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ResponseAmount = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_lineitem'


class AgencyDefinedCategoryItems(models.Model):
    LineItem = models.ForeignKey(LineItem, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_agencydefinedcategoryitems'


class ServicingRoleItems(models.Model):
    LineItem = models.ForeignKey(LineItem, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_servicingroleitems'


class ServicingRoleItem(models.Model):
    ServicingRoleItems = models.ForeignKey(ServicingRoleItems, on_delete=models.CASCADE)
    Description = models.TextField(null=True, blank=True)
    EmployeeLookupCode = models.CharField(max_length=10, null=True, blank=True)
    Role = models.CharField(max_length=30, null=True, blank=True)
    Code = models.CharField(max_length=3, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_servicingroleitem'


class AttachmentItem(models.Model):
    AttachmentItems = models.ForeignKey(AttachmentItems, on_delete=models.CASCADE, blank=True, null=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_attachmentitem'


class AttachmentValue(models.Model):
    AttachmentItem = models.ForeignKey(AttachmentItem, on_delete=models.CASCADE, blank=True, null=True)
    AccountID = models.IntegerField(null=True, blank=True)
    AccountTypeCode = models.CharField(max_length=4, blank=True, null=True)
    AttachedDate = models.DateTimeField(blank=True, null=True)
    AttachmentID = models.IntegerField(null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    EditedDate = models.DateTimeField(blank=True, null=True)
    Folder = models.CharField(max_length=60, blank=True, null=True)
    GeneratedByCode = models.CharField(max_length=30, blank=True, null=True)
    InactiveDate = models.DateTimeField(blank=True, null=True)
    IsInactive = models.BooleanField(blank=True, null=True)
    IsSystemGenerated = models.BooleanField(blank=True, null=True)
    ReceivedDate = models.DateTimeField(blank=True, null=True)
    SecurityAccessLevelCode = models.CharField(max_length=30, blank=True, null=True)
    SubFolder1 = models.CharField(max_length=30, blank=True, null=True)
    SubFolder2 = models.CharField(max_length=30, blank=True, null=True)
    Summary = models.TextField(null=True, blank=True)
    InsertedByCode = models.CharField(max_length=30, blank=True, null=True)
    UpdatedByCode = models.CharField(max_length=30, blank=True, null=True)
    ClientAccessExpireOnDate = models.DateTimeField(blank=True, null=True)
    ClientAccessible = models.BooleanField(blank=True, null=True)
    SubFolder3 = models.CharField(max_length=30, blank=True, null=True)
    SubFolder4 = models.CharField(max_length=30, blank=True, null=True)
    SubFolder5 = models.CharField(max_length=30, blank=True, null=True)
    AccessedDate = models.DateTimeField(blank=True, null=True)
    DoNotPurge = models.BooleanField(blank=True, null=True)
    DoNotPurgeExpireOnDate = models.DateTimeField(blank=True, null=True)
    EmployeeSignature = models.CharField(max_length=30, blank=True, null=True)
    ReplaceEmployeeSignature = models.BooleanField(blank=True, null=True)
    IsImportantPolicyDocument = models.BooleanField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_attachmentvalue'


class AgencyStructures(models.Model):
    AttachmentValue = models.ForeignKey(AttachmentValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_agencystructures'


class AgencyStructureItem(models.Model):
    AgencyStructures = models.ForeignKey(AgencyStructures, on_delete=models.CASCADE, null=True, blank=True)
    AgencyCode = models.CharField(max_length=4, null=True, blank=True)
    BranchCode = models.CharField(max_length=4, null=True, blank=True)
    DepartmentCode = models.CharField(max_length=4, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_agencystructureitem'


class AttachedTos(models.Model):
    AttachmentValue = models.ForeignKey(AttachmentValue, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_attachedtos'


class AttachedToItem(models.Model):
    AttachedTos = models.ForeignKey(AttachedTos, on_delete=models.CASCADE, null=True, blank=True)
    AttachedToID = models.IntegerField(null=True, blank=True)
    AttachedToType = models.CharField(max_length=30, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_attachedtoitem'


class Files(models.Model):
    AttachmentValue = models.ForeignKey(AttachmentValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_files'


class FileDetailItem(models.Model):
    Files = models.ForeignKey(Files, on_delete=models.CASCADE, null=True, blank=True)
    Extension = models.CharField(max_length=10, null=True, blank=True)
    FileName = models.CharField(max_length=120, null=True, blank=True)
    Length = models.IntegerField(null=True, blank=True)
    TicketName = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'marketedpolicy_filedetailitem'

class SubmissionType(models.Model):
    Name = models.CharField(max_length=100, unique=True)
    HTMLContent = models.TextField()
    IsActive = models.BooleanField(null=True, blank=True, default=True)
    
    def __str__(self):
        return self.Name

    class Meta:
        managed = False
        db_table = 'marketedpolicy_submissiontype'

class IndustryType(models.Model):
    Name = models.CharField(max_length=100, unique=True)
    HTMLContent = models.TextField()
    IsActive = models.BooleanField(null=True, blank=True, default=True)

    def __str__(self):
        return self.Name

    class Meta:
        managed = False
        db_table = 'marketedpolicy_industrytype'

class CLSubmission(models.Model):
    affiliate = models.ForeignKey(Affiliate, on_delete=models.CASCADE, null=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.DO_NOTHING, null=True, blank=True)
    submission_type = models.ForeignKey(SubmissionType, on_delete=models.SET_NULL, null=True, blank=True)
    industry_type = models.ForeignKey(IndustryType, on_delete=models.SET_NULL, null=True, blank=True)
    supplemental_applications = models.CharField(max_length=255, null=True, blank=True)

    agency_name = models.CharField(max_length=255)
    agency_contact_email = models.EmailField()
    client_name = models.CharField(max_length=255)
    company_fein = models.CharField(max_length=50, blank=True)

    status_of_policy = models.CharField(max_length=10, choices=[("REN", "Renewal"), ("NEW", "New")])
    pia_controlled_policy = models.BooleanField(default=False)
    recent_carrier = models.CharField(max_length=255, blank=True)

    policy_effective_date = models.DateField(null=True, blank=True)
    quote_need_by = models.DateField(null=True, blank=True)

    expiring_premium = models.CharField(max_length=255, null=True, blank=True)
    requested_premium = models.CharField(max_length=255, null=True, blank=True)

    office_control_policy = models.BooleanField(default=False)
    competition_on_account = models.BooleanField(default=False)
    new_venture = models.BooleanField(default=False)
    lapse_in_coverage = models.BooleanField(default=False)
    lapse_duration = models.IntegerField(null=True, blank=True)
    midterm_move = models.BooleanField(default=False)
    midterm_move_reason = models.TextField(blank=True)

    housing_types = models.JSONField(default=list, blank=True)  
    contractor_license = models.CharField(max_length=255, blank=True)

    package_required_uploads = models.CharField(max_length=255, blank=True)
    package_optional_uploads = models.JSONField(default=list, blank=True)
    package_other_upload_description = models.TextField(blank=True)

    no_work_comp_but_employees = models.BooleanField(default=False)
    interested_in_loss_sensitive = models.BooleanField(default=False)
    quote_with_options = models.JSONField(default=list, blank=True)
    required_uploads = models.JSONField(default=list, blank=True)
    work_comp_checklist = models.JSONField(default=list, blank=True)
    other_upload_description = models.TextField(blank=True)

    date_business_established = models.DateField(null=True, blank=True)
    employer_contribution = models.CharField(max_length=50, blank=True)
    number_total_employees = models.IntegerField(null=True, blank=True)
    number_eligible_employees = models.IntegerField(null=True, blank=True)
    line_of_coverage = models.JSONField(default=list, blank=True)
    benefits_funding_type = models.CharField(max_length=20, blank=True)
    submission_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    activity = models.ForeignKey(Activity, on_delete=models.SET_NULL, null=True, blank=True)
    is_draft = models.BooleanField(null=True, blank=True, default=False)

    def __str__(self):
        return f"Submission #{self.id} - {self.client_name}"

    class Meta:
        managed = False
        db_table = 'marketedpolicy_clsubmission'

class SubmissionCompany(models.Model):
    class Category(models.TextChoices):
        QUOTED = "quoted", "Quoted Carrier"
        APPROACH = "approach", "Approach Company"
        DO_NOT_APPROACH = "do_not_approach", "Do Not Approach Company"
        PACKAGE_QUOTED = "package_quoted", "Package Quoted Carrier"
        PACKAGE_APPROACH = "package_approach", "Package Approach Company"
        PACKAGE_DO_NOT_APPROACH = "package_do_not_approach", "Package Do Not Approach Company"

    submission = models.ForeignKey(CLSubmission, on_delete=models.CASCADE, related_name="submission_companies")
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True)
    broker = models.ForeignKey(Broker, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.CharField(max_length=50, choices=Category.choices)
    preference = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        verbose_name = "Submission Company"
        verbose_name_plural = "Submission Companies"
        managed = False
        db_table = 'marketedpolicy_submissioncompany'

    def __str__(self):
        return f"{self.submission} - {self.get_category_display()}"