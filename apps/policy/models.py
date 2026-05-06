from django.db import models
import django
from django.utils import timezone
from apps.client.models import Client
from apps.core.models import User


class Policy(models.Model):
    AccountID = models.IntegerField(null=True, blank=True)
    AgencyCode = models.CharField(max_length=10, null=True, blank=True)
    AgencyCommissionAmount = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    AgencyCommissionPercent = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    AgencyCommissionType = models.CharField(max_length=5, blank=True, null=True)
    AgreementID = models.IntegerField(blank=True, null=True)
    AnnualizedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    AnnualizedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    BranchCode = models.CharField(max_length=3, null=True, blank=True)
    DefaultCommissionAgreement = models.BooleanField(null=True, blank=True)
    DepartmentCode = models.CharField(max_length=6, null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    EffectiveDate = models.DateField(null=True, blank=True)
    EstimatedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    EstimatedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    ExpirationDate = models.DateField(null=True, blank=True)
    IsProspectivePolicy = models.BooleanField(null=True, blank=True)
    IssuingCompanyLookupCode = models.CharField(max_length=6, null=True, blank=True)
    IssuingLocationCode = models.CharField(max_length=6, null=True, blank=True)
    LineEstimatedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    LineEstimatedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    LineTypeCode = models.CharField(max_length=6, null=True, blank=True)
    PayableContractID = models.IntegerField(blank=True, null=True)
    PolicyID = models.IntegerField(blank=True, null=True)
    PolicyNumber = models.CharField(max_length=30, null=True, blank=True)
    PolicyTypeCode = models.CharField(max_length=6, null=True, blank=True)
    PrefillID = models.IntegerField(blank=True, null=True)
    PremiumPayableLookupCode = models.CharField(max_length=10, null=True, blank=True)
    PremiumPayableTypeCode = models.CharField(max_length=6, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)
    Source = models.CharField(max_length=120, null=True, blank=True)
    StatusCode = models.CharField(max_length=10, null=True, blank=True)
    Timestamp = models.DateTimeField(null=True, blank=True, default=timezone.now)
    MultiCarrierSchedule = models.BooleanField(null=True, blank=True)
    Downloaded = models.CharField(max_length=30, null=True, blank=True)
    EstimatedMonthlyCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    EstimatedMonthlyPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    TurnOffPolicyDownload = models.BooleanField(null=True, blank=True)
    CPAAuthorized = models.BooleanField(null=True, blank=True)
    OverrideCommissionAgreementPercentageOrAmount = models.BooleanField(blank=True, null=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)
    SyncMessage = models.TextField(null=True, blank=True)
    CreatedBy = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    CreatedOn = models.DateTimeField(default=django.utils.timezone.now, null=True, blank=True)
    PolicyGUID = models.CharField(max_length=240, null=True, blank=True)

    @property
    def list_record(self):
        return "%s: %s:  %s - %s" % (self.id, self.PolicyNumber, self.EffectiveDate, self.ExpirationDate)

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Policies"
        managed = False
        db_table = 'policy_policy'


class BillingModeOption(models.Model):
    Policy = models.ForeignKey(Policy, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=12, null=True, blank=True)
    Value = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'policy_billingmodeoption'


class PolicyLineTypeCode(models.Model):
    EpicID = models.IntegerField()
    PolicyType = models.BooleanField(null=True, blank=True)
    LineType = models.BooleanField(null=True, blank=True)
    TypeCode = models.CharField(max_length=4)
    Description = models.CharField(max_length=100, null=True, blank=True)
    TypeOfBusinessCode = models.CharField(max_length=2, null=True, blank=True)
    Department = models.CharField(max_length=4, null=True, blank=True)
    ProfitCenter = models.CharField(max_length=4, null=True, blank=True)
    TermCode = models.CharField(max_length=10, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.TypeCode}, {self.Description}, {self.TypeOfBusinessCode}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'policy_policylinetypecode'
    

YES_NO_CHOICES = [('Yes', 'Yes'), ('No', 'No')]
LINES_CHOICES = [
    ('Personal Lines', 'Personal Lines'),
    ('Commercial Lines', 'Commercial Lines'),
    ('Employee Benefits', 'Employee Benefits'),
]
LINE_OF_BUSINESS_CHOICES = [
    ('Worker Compensation', 'Worker Compensation'),
    ('Package / BOP', 'Package / BOP'),
    ('Management Liability', 'Management Liability'),
]
AGENCY_CODE_CHOICES = [
    ('No', 'No, place with PIA master code.'),
    ('Yes', 'Yes'),
]
MIDTERM_CHOICES = [('Yes', 'Yes'), ('No', 'No')]
BUSINESS_TYPE_CHOICES = [
    ('New Business', 'New Business'),
    ('Rolling Policy to PIA', 'Rolling Policy to PIA')
]


class BORSubmission(models.Model):
    AgencyName = models.CharField(max_length=255)
    AgencyContactEmail = models.EmailField()
    LinesOfBOR = models.CharField(max_length=50, choices=LINES_CHOICES)
    PersonalLineCarrier = models.CharField(max_length=255, blank=True, null=True)
    CommercialLineCarrier = models.CharField(max_length=255, blank=True, null=True)
    IsWorkerCompensation = models.BooleanField(null=True, blank=True)
    IsPackageBOP = models.BooleanField(null=True, blank=True)
    IsManagementLiability = models.BooleanField(null=True, blank=True)
    EmployeeBenefitsCarrier = models.CharField(max_length=255, blank=True, null=True)
    HasAgencyCode = models.CharField(max_length=10, choices=AGENCY_CODE_CHOICES)
    AgencyCodeInput = models.CharField(max_length=100, blank=True, null=True)
    MidtermRequest = models.CharField(max_length=3, choices=MIDTERM_CHOICES)
    BusinessType = models.CharField(max_length=50, choices=BUSINESS_TYPE_CHOICES)
    InsuredName = models.CharField(max_length=255)
    BOROnLetterhead = models.CharField(max_length=3, choices=YES_NO_CHOICES)
    BORSignedCorrectly = models.CharField(max_length=3, choices=YES_NO_CHOICES)
    OperationsDescription = models.TextField(blank=True, null=True)

    User = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    Activity = models.ForeignKey('activity.Activity', on_delete=models.SET_NULL, null=True, blank=True)
    Affiliate = models.ForeignKey('broker.Broker', on_delete=models.SET_NULL, null=True, blank=True)
    Client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'policy_borsubmission'


class PolicyInfo(models.Model):
    FORM_TYPE_CHOICES = [
        ("WorkerComp", "Worker Compensation"),
        ("Commercial", "Commercial"),
        ("Personal", "Personal"),
    ]

    BORSubmission = models.ForeignKey(BORSubmission, on_delete=models.CASCADE, related_name="PolicyForms")
    FormType = models.CharField(max_length=20, choices=FORM_TYPE_CHOICES)
    LineOfBusiness = models.CharField(max_length=255, null=True)
    PolicyNumber = models.CharField(max_length=100, null=True)
    EffectiveDate = models.DateField(blank=True, null=True)
    ExpirationDate = models.DateField(blank=True, null=True)
    EstimatedPremium = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    WCClassCode = models.CharField(max_length=4, blank=True, null=True)
    NAICSCode = models.CharField(max_length=6, blank=True, null=True)

    def __str__(self):
        return f"{self.FormType} - {self.PolicyNumber}"

    class Meta:
        managed = False
        db_table = 'policy_policyinfo'
    
class BORFormConfig(models.Model):
    line_type = models.CharField(max_length=255,unique=True)
    email = models.EmailField(blank=True,null=True)
    type = models.CharField(max_length=100,blank=True,null=True)
    who_owner_code = models.CharField(max_length=50,blank=True,null=True,)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "BOR Form Configuration"
        verbose_name_plural = "BOR Form Configurations"
        ordering = ["line_type"]
        managed = False
        db_table = 'policy_borformconfig'

    def __str__(self):
        return self.line_type
    
class DocumentRequest(models.Model):
    AGENCY_ACCESS_CHOICES = [
        ('I confirm that our agency does not have access to this carrier.',
         'I confirm that our agency does not have access to this carrier.'),
        ('I do have access but am unable to locate the document',
         'I do have access but am unable to locate the document'),
    ]

    AgencyAccessConfirmation = models.CharField(
        max_length=255,
        choices=AGENCY_ACCESS_CHOICES,
    )

    AgencyName = models.CharField(max_length=255)
    AgencyContactEmail = models.EmailField()
    ClientName = models.CharField(max_length=255)
    PolicyNumber = models.CharField(max_length=100, blank=True, null=True)

    LossRuns = models.BooleanField(default=False)
    Endorsement = models.BooleanField(default=False)
    CurrentDeclarationsPage = models.BooleanField(default=False)
    FutureRenewalDeclarationsPage = models.BooleanField(default=False)
    CancellationNotice = models.BooleanField(default=False)
    ReinstatementNotice = models.BooleanField(default=False)
    BillingInfo = models.BooleanField(default=False)
    ClaimInfo = models.BooleanField(default=False)
    AuditInfo = models.BooleanField(default=False)
    Other = models.BooleanField(default=False)

    OtherDocument = models.CharField(max_length=255, blank=True, null=True)
    LossRunDetails = models.TextField(blank=True, null=True)

    User = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    Activity = models.ForeignKey('activity.Activity', on_delete=models.SET_NULL, null=True, blank=True)
    Affiliate = models.ForeignKey('broker.Broker', on_delete=models.SET_NULL, null=True, blank=True)
    Client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.ClientName} ({self.PolicyNumber or 'No Policy #'})"

    class Meta:
        managed = False
        db_table = 'policy_documentrequest'

class LinkPolicy(models.Model):
    PolicyID = models.BigIntegerField(primary_key=True, db_column='PolicyID')
    QuoteID = models.BigIntegerField(blank=True, null=True, db_column='QuoteID')
    ApplicationID = models.BigIntegerField(blank=True, null=True, db_column='ApplicationID')
    ApplicantID = models.ForeignKey('LinkClient', on_delete=models.CASCADE, db_column='ApplicantID')
    CompanyID = models.ForeignKey('LinkCompany', on_delete=models.CASCADE, db_column='CompanyID')
    CoverageID = models.IntegerField(db_column='CoverageID')
    FirstNamedInsured = models.CharField(max_length=150, blank=True, null=True, db_column='FirstNamedInsured')
    DBA = models.CharField(max_length=45, blank=True, null=True, db_column='DBA')
    NAICSID = models.IntegerField(blank=True, null=True, db_column='NAICSID')
    NAICS = models.CharField(max_length=10, blank=True, null=True, db_column='NAICS')
    CalcCode = models.CharField(max_length=20, blank=True, null=True, db_column='CalcCode')
    CalcCodeID = models.IntegerField(blank=True, null=True, db_column='CalcCodeID')
    ClassCode = models.CharField(max_length=7, blank=True, null=True, db_column='ClassCode')
    ClassRate = models.FloatField(blank=True, null=True, db_column='ClassRate')
    ClassDesc = models.TextField(blank=True, null=True, db_column='ClassDesc')
    ClassCode2 = models.TextField(blank=True, null=True, db_column='ClassCode2')
    ClassRate2 = models.TextField(blank=True, null=True, db_column='ClassRate2')
    ClassDesc2 = models.TextField(blank=True, null=True, db_column='ClassDesc2')
    ProducerID = models.ForeignKey('LinkProducer', on_delete=models.CASCADE, db_column='ProducerID')
    PolicyNumber = models.CharField(max_length=25, db_column='PolicyNumber')
    PolicyNo_dup = models.CharField(max_length=45, blank=True, null=True, db_column='PolicyNo_dup')
    BusinessType = models.CharField(max_length=45, blank=True, null=True, db_column='BusinessType')
    ReplacePolicyNo = models.CharField(max_length=55, blank=True, null=True, db_column='ReplacePolicyNo')
    PolicyServiced = models.CharField(max_length=15, blank=True, null=True, db_column='PolicyServiced')
    CoverageType = models.CharField(max_length=20, blank=True, null=True, db_column='CoverageType')
    SicID = models.IntegerField(blank=True, null=True, db_column='SicID')
    SICCode = models.CharField(max_length=10, blank=True, null=True, db_column='SICCode')
    ReceivedDate = models.DateField(blank=True, null=True, db_column='ReceivedDate')
    EffectiveDate = models.DateField(blank=True, null=True, db_column='EffectiveDate')
    SixMonthTerm = models.BooleanField(blank=True, null=True, db_column='SixMonthTerm')
    ExpirationDate = models.DateField(blank=True, null=True, db_column='ExpirationDate')
    PremiumAmount = models.FloatField(db_column='PremiumAmount')
    CommissionPer = models.FloatField(db_column='CommissionPer')
    BillingType = models.CharField(max_length=20, db_column='BillingType')
    PolicyStatus = models.CharField(max_length=20, blank=True, null=True, db_column='PolicyStatus')
    DeskNumber = models.CharField(max_length=100, blank=True, null=True, db_column='DeskNumber')
    PolicyMemo = models.CharField(max_length=155, blank=True, null=True, db_column='PolicyMemo')
    ReferenceCodes = models.CharField(max_length=25, blank=True, null=True, db_column='ReferenceCodes')
    Claim = models.BooleanField(blank=True, null=True, db_column='Claim')
    BoundDirect = models.BooleanField(blank=True, null=True, db_column='BoundDirect')
    CreatedBy = models.CharField(max_length=35, db_column='CreatedBy')
    CreationDate = models.DateTimeField(blank=True, null=True, db_column='CreationDate')
    ModifiedBy = models.CharField(max_length=25, blank=True, null=True, db_column='ModifiedBy')
    ModificationDate = models.DateTimeField(blank=True, null=True, db_column='ModificationDate')
    EffDate = models.DateField(blank=True, null=True, db_column='EffDate')
    OldCompanyID = models.BigIntegerField(blank=True, null=True, db_column='OldCompanyID')
    OldDeskNumber = models.CharField(max_length=15, blank=True, null=True, db_column='OldDeskNumber')
    OldCoverageID = models.IntegerField(blank=True, null=True, db_column='OldCoverageID')

    class Meta:
        managed = False
        db_table = 'link_policy'


class LinkProducer(models.Model):
    ProducerID = models.BigIntegerField(primary_key=True, db_column='ProducerID')
    UserId = models.IntegerField(db_column='UserId')
    ProducerType = models.CharField(max_length=25, db_column='ProducerType')
    Agency = models.CharField(max_length=105, db_column='Agency')
    DBA = models.CharField(max_length=155, blank=True, null=True, db_column='DBA')
    Principle = models.CharField(max_length=155, db_column='Principle')
    ProducerCode1 = models.CharField(max_length=10, blank=True, null=True, db_column='ProducerCode1')
    ProducerCode = models.CharField(max_length=10, blank=True, null=True, db_column='ProducerCode')
    EpicCode = models.CharField(max_length=15, blank=True, null=True, db_column='EpicCode')
    PIASplit = models.FloatField(blank=True, null=True, db_column='PIASplit')
    ProducerSplit = models.FloatField(blank=True, null=True, db_column='ProducerSplit')
    ThirdSplit = models.FloatField(blank=True, null=True, db_column='ThirdSplit')
    ThirdSplit_ProducerID = models.IntegerField(blank=True, null=True, db_column='ThirdSplit_ProducerID')
    CodeNew = models.BooleanField(blank=True, null=True, db_column='CodeNew')
    CodeRN = models.BooleanField(blank=True, null=True, db_column='CodeRN')
    CodeCL = models.BooleanField(blank=True, null=True, db_column='CodeCL')
    CodePL = models.BooleanField(blank=True, null=True, db_column='CodePL')
    CodeSC = models.BooleanField(blank=True, null=True, db_column='CodeSC')
    CodeSIH = models.IntegerField(blank=True, null=True, db_column='CodeSIH')
    PIASplit_CalcCode = models.CharField(max_length=10, blank=True, null=True, db_column='PIASplit_CalcCode')
    ProducerSplit_CalcCode = models.CharField(max_length=10, blank=True, null=True, db_column='ProducerSplit_CalcCode')
    ThirdSplit_CalcCode = models.CharField(max_length=10, blank=True, null=True, db_column='ThirdSplit_CalcCode')
    Notes = models.CharField(max_length=155, blank=True, null=True, db_column='Notes')
    CalcCode = models.CharField(max_length=20, blank=True, null=True, db_column='CalcCode')
    InHouseCode = models.CharField(max_length=45, blank=True, null=True, db_column='InHouseCode')
    MonthlyFee = models.FloatField(blank=True, null=True, db_column='MonthlyFee')
    ProfitSharing = models.FloatField(blank=True, null=True, db_column='ProfitSharing')
    Phone = models.CharField(max_length=25, db_column='Phone')
    phone_type = models.CharField(max_length=15, db_column='phone_type')
    phone_desc = models.CharField(max_length=155, db_column='phone_desc')
    Extension = models.CharField(max_length=10, db_column='Extension')
    Address = models.CharField(max_length=155, db_column='Address')
    Address2 = models.CharField(max_length=55, blank=True, null=True, db_column='Address2')
    City = models.CharField(max_length=55, blank=True, null=True, db_column='City')
    State = models.CharField(max_length=55, blank=True, null=True, db_column='State')
    Zip = models.CharField(max_length=20, blank=True, null=True, db_column='Zip')
    MailTo = models.BooleanField(blank=True, null=True, db_column='MailTo')
    CommissionID = models.BigIntegerField(blank=True, null=True, db_column='CommissionID')
    Fax = models.CharField(max_length=255, blank=True, null=True, db_column='Fax')
    EOSavingPlan = models.BooleanField(blank=True, null=True, db_column='EOSavingPlan')
    ESPia = models.BooleanField(blank=True, null=True, db_column='ESPia')
    FSC = models.CharField(max_length=255, blank=True, null=True, db_column='FSC')
    LinePia = models.CharField(max_length=255, blank=True, null=True, db_column='LinePia')
    PreferredCL = models.BooleanField(blank=True, null=True, db_column='PreferredCL')
    ContactDate = models.DateField(blank=True, null=True, db_column='ContactDate')
    YearJoined = models.CharField(max_length=10, blank=True, null=True, db_column='YearJoined')
    DOB = models.DateField(blank=True, null=True, db_column='DOB')
    TerminationDate = models.DateField(blank=True, null=True, db_column='TerminationDate')
    PayrollID = models.CharField(max_length=15, blank=True, null=True, db_column='PayrollID')
    Email = models.CharField(max_length=255, blank=True, null=True, db_column='Email')
    email_type = models.CharField(max_length=12, db_column='email_type')
    email_desc = models.CharField(max_length=55, db_column='email_desc')
    CommentSection = models.CharField(max_length=255, blank=True, null=True, db_column='CommentSection')
    Email2 = models.CharField(max_length=255, blank=True, null=True, db_column='Email2')
    email2_types = models.CharField(max_length=155, db_column='email2_types')
    email2_desc = models.CharField(max_length=255, db_column='email2_desc')
    MailingAddress1 = models.CharField(max_length=255, blank=True, null=True, db_column='MailingAddress1')
    MailingAddress2 = models.CharField(max_length=55, blank=True, null=True, db_column='MailingAddress2')
    City2 = models.CharField(max_length=55, blank=True, null=True, db_column='City2')
    State2 = models.CharField(max_length=55, blank=True, null=True, db_column='State2')
    Zip2 = models.CharField(max_length=20, blank=True, null=True, db_column='Zip2')
    Phone2 = models.CharField(max_length=255, blank=True, null=True, db_column='Phone2')
    phone2_types = models.CharField(max_length=255, db_column='phone2_types')
    phone2_desc = models.CharField(max_length=255, db_column='phone2_desc')
    License_Nos = models.TextField(blank=True, null=True, db_column='License_Nos')
    License_Dates = models.TextField(blank=True, null=True, db_column='License_Dates')
    License_States = models.TextField(blank=True, null=True, db_column='License_States')
    NPN_Nos = models.TextField(blank=True, null=True, db_column='NPN_Nos')
    NPN_types = models.CharField(max_length=255, blank=True, null=True, db_column='NPN_types')
    NPN_names = models.TextField(blank=True, null=True, db_column='NPN_names')
    User_IDs = models.TextField(blank=True, null=True, db_column='User_IDs')
    User_CarrierIDs = models.CharField(max_length=255, blank=True, null=True, db_column='User_CarrierIDs')
    User_Notes = models.TextField(blank=True, null=True, db_column='User_Notes')
    Sub_codes = models.TextField(blank=True, null=True, db_column='Sub_codes')
    Subcode_CarrierIDs = models.CharField(max_length=255, blank=True, null=True, db_column='Subcode_CarrierIDs')
    Subcode_Notes = models.TextField(blank=True, null=True, db_column='Subcode_Notes')
    Appts_CarrierIDs = models.CharField(max_length=255, blank=True, null=True, db_column='Appts_CarrierIDs')
    Appts_Notes = models.TextField(blank=True, null=True, db_column='Appts_Notes')
    status = models.CharField(max_length=255, blank=True, null=True, db_column='status')
    SpokenLanguages = models.CharField(max_length=255, blank=True, null=True, db_column='SpokenLanguages')
    ams = models.CharField(max_length=35, blank=True, null=True, db_column='ams')
    pl_comparative_rater = models.CharField(max_length=35, blank=True, null=True, db_column='pl_comparative_rater')
    AllClientAccess = models.BooleanField(blank=True, null=True, db_column='AllClientAccess')
    EO_Carrier = models.CharField(max_length=35, blank=True, null=True, db_column='EO_Carrier')
    EO_PolicyNo = models.CharField(max_length=25, blank=True, null=True, db_column='EO_PolicyNo')
    EO_ExpirationDate = models.DateField(blank=True, null=True, db_column='EO_ExpirationDate')
    EO_Ext = models.IntegerField(blank=True, null=True, db_column='EO_Ext')
    EO_Premium = models.FloatField(blank=True, null=True, db_column='EO_Premium')
    EO_Limits = models.FloatField(blank=True, null=True, db_column='EO_Limits')
    EO_Company = models.CharField(max_length=155, blank=True, null=True, db_column='EO_Company')
    EO_Contact = models.CharField(max_length=75, blank=True, null=True, db_column='EO_Contact')
    EO_Email = models.CharField(max_length=55, blank=True, null=True, db_column='EO_Email')
    EO_Phone = models.CharField(max_length=35, blank=True, null=True, db_column='EO_Phone')
    EO_Notes = models.CharField(max_length=255, blank=True, null=True, db_column='EO_Notes')
    CreatedBy = models.CharField(max_length=35, blank=True, null=True, db_column='CreatedBy')
    CreationDate = models.DateTimeField(blank=True, null=True, db_column='CreationDate')
    ModifiedBy = models.CharField(max_length=255, blank=True, null=True, db_column='ModifiedBy')
    MofiedDate = models.DateField(blank=True, null=True, db_column='MofiedDate')
    Email2_back = models.TextField(blank=True, null=True, db_column='Email2_back')
    Email2_types_back = models.TextField(blank=True, null=True, db_column='Email2_types_back')

    class Meta:
        managed = False
        db_table = 'link_producer'

class LinkCompany(models.Model):
    CompanyID = models.BigIntegerField(primary_key=True, db_column='CompanyID')
    Company = models.CharField(max_length=75, db_column='Company')
    Website = models.CharField(max_length=75, blank=True, null=True, db_column='Website')
    CarrierCode = models.CharField(max_length=15, blank=True, null=True, db_column='CarrierCode')
    Designation = models.CharField(max_length=10, blank=True, null=True, db_column='Designation')
    IssuingCompany = models.CharField(max_length=5, blank=True, null=True, db_column='IssuingCompany')
    Code = models.CharField(max_length=25, blank=True, null=True, db_column='Code')
    Code2 = models.CharField(max_length=15, blank=True, null=True, db_column='Code2')
    Code3 = models.CharField(max_length=15, blank=True, null=True, db_column='Code3')
    CodeCommercial = models.CharField(max_length=25, blank=True, null=True, db_column='CodeCommercial')
    CodeCommercial2 = models.CharField(max_length=15, blank=True, null=True, db_column='CodeCommercial2')
    CodeCommercial3 = models.CharField(max_length=15, blank=True, null=True, db_column='CodeCommercial3')
    NAICS = models.CharField(max_length=15, blank=True, null=True, db_column='NAICS')
    BindingAuthority = models.BooleanField(blank=True, null=True, db_column='BindingAuthority')
    BrokerFee = models.CharField(max_length=15, blank=True, null=True, db_column='brokerFee')
    ProfitShare = models.CharField(max_length=15, blank=True, null=True, db_column='profitShare')
    SubcodesAvailable = models.BooleanField(blank=True, null=True, db_column='SubcodesAvailable')
    SubcodesNotes = models.CharField(max_length=75, blank=True, null=True, db_column='SubcodesNotes')
    CoverageType = models.CharField(max_length=100, blank=True, null=True, db_column='CoverageType')
    Logo = models.TextField(blank=True, null=True, db_column='Logo')
    CreatedBy = models.CharField(max_length=25, blank=True, null=True, db_column='CreatedBy')
    CreationDate = models.DateTimeField(blank=True, null=True, db_column='CreationDate')
    status = models.BooleanField(blank=True, null=True, db_column='status')
    PCount = models.IntegerField(blank=True, null=True, db_column='PCount')

    class Meta:
        managed = False
        db_table = 'link_company'

class LinkClient(models.Model):
    ApplicantID = models.BigIntegerField(primary_key=True, db_column='ApplicantID')
    ContactType = models.CharField(max_length=45, blank=True, null=True, db_column='ContactType')
    ApplicantName = models.CharField(max_length=155, blank=True, null=True, db_column='ApplicantName')
    ClientName_Clean = models.CharField(max_length=155, blank=True, null=True, db_column='ClientName_Clean')
    DBA = models.CharField(max_length=155, blank=True, null=True, db_column='DBA')
    NAICSID = models.IntegerField(blank=True, null=True, db_column='NAICSID')
    NAICS = models.CharField(max_length=10, blank=True, null=True, db_column='NAICS')
    SicCode = models.CharField(max_length=15, blank=True, null=True, db_column='SicCode')
    AnnualSales = models.FloatField(blank=True, null=True, db_column='AnnualSales')
    TotalPayroll = models.FloatField(blank=True, null=True, db_column='TotalPayroll')
    EmployeesFullTime = models.FloatField(blank=True, null=True, db_column='EmployeesFullTime')
    EmployeesPartTime = models.FloatField(blank=True, null=True, db_column='EmployeesPartTime')
    Attention = models.CharField(max_length=55, blank=True, null=True, db_column='Attention')
    Address1 = models.CharField(max_length=255, blank=True, null=True, db_column='Address1')
    Address2 = models.CharField(max_length=55, blank=True, null=True, db_column='Address2')
    State = models.CharField(max_length=30, blank=True, null=True, db_column='State')
    City = models.CharField(max_length=25, blank=True, null=True, db_column='City')
    Zip = models.CharField(max_length=6, blank=True, null=True, db_column='Zip')
    Phone = models.CharField(max_length=25, blank=True, null=True, db_column='Phone')
    Email = models.CharField(max_length=55, blank=True, null=True, db_column='Email')
    Mobile = models.CharField(max_length=25, blank=True, null=True, db_column='Mobile')
    Status = models.SmallIntegerField(blank=True, null=True, db_column='Status')
    UserID = models.IntegerField(db_column='UserID')
    CreatedBy = models.CharField(max_length=35, blank=True, null=True, db_column='CreatedBy')
    CreationDate = models.DateTimeField(blank=True, null=True, db_column='CreationDate')
    ModifiedBy = models.CharField(max_length=35, blank=True, null=True, db_column='ModifiedBy')
    ModificationDate = models.DateTimeField(blank=True, null=True, db_column='ModificationDate')
    LobCount = models.FloatField(blank=True, null=True, db_column='LobCount')
    PolicyCount = models.FloatField(blank=True, null=True, db_column='PolicyCount')

    class Meta:
        managed = False
        db_table = 'link_client'


class EndorsementRequest(models.Model):
    # --- metadata ---
    created_at = models.DateTimeField(auto_now_add=True)

    Policy = models.ForeignKey(Policy, on_delete=models.CASCADE)
    User = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    Activity = models.ForeignKey('activity.Activity', on_delete=models.SET_NULL, null=True, blank=True)
    Affiliate = models.ForeignKey('broker.Broker', on_delete=models.SET_NULL, null=True, blank=True)
    Client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    
    # --- Agency ---
    AgencyAccessConfirmation = models.CharField(max_length=255)
    AgencyContactEmail = models.EmailField()

    # --- Request ---
    TypeOfChange = models.CharField(max_length=50)
    EndorsementDateRequested = models.DateField(null=True, blank=True)
    CoverageType = models.CharField(max_length=100)
    RequestEndorsementType = models.CharField(max_length=100, blank=True)

    # --- WOS ---
    JobSiteAddress = models.CharField(max_length=255, blank=True)
    VendorOrCompanyWOS = models.TextField(blank=True)
    EffectiveDateWOS = models.DateField(null=True, blank=True)
    JobDescription = models.TextField(blank=True)

    # --- Address Change ---
    AddressChange = models.JSONField(null=True, blank=True)
    AddressType = models.CharField(max_length=50, blank=True)

    AddressToStreet1 = models.CharField(max_length=100, blank=True)
    AddressToStreet2 = models.CharField(max_length=100, blank=True)
    AddressToCity = models.CharField(max_length=60, blank=True)
    AddressToState = models.CharField(max_length=60, blank=True)
    AddressToPostalCode = models.CharField(max_length=20, blank=True)

    AddressDeleteStreet1 = models.CharField(max_length=100, blank=True)
    AddressDeleteStreet2 = models.CharField(max_length=100, blank=True)
    AddressDeleteCity = models.CharField(max_length=60, blank=True)
    AddressDeleteState = models.CharField(max_length=60, blank=True)
    AddressDeletePostalCode = models.CharField(max_length=20, blank=True)

    # --- Business Change ---
    BusinessOperationsChanged = models.CharField(max_length=10, blank=True)
    ReasonForBusinessChange = models.CharField(max_length=255, blank=True)

    PayrollBusinessOperationsChanged = models.CharField(max_length=10, blank=True)
    PayrollReasonForBusinessChange = models.CharField(max_length=10, blank=True)
    DescribePayrollClassCodeChangeReason = models.CharField(max_length=255, blank=True)

    # --- Cancellation ---
    DocumentType = models.CharField(max_length=50, blank=True)
    CancellationMethod = models.CharField(max_length=50, blank=True)
    ReasonForCancellation = models.CharField(max_length=255, blank=True)
    PolicyTerm = models.CharField(max_length=100, blank=True)

    # --- Client ---
    ClientFEIN = models.CharField(max_length=20, blank=True)
    name_of_corporation = models.CharField(max_length=255, blank=True)
    fein = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    reason_for_exclusion_inclusion = models.CharField(max_length=255, blank=True)

    # --- Commercial Auto ---
    commercial_auto_endorsement_type = models.CharField(max_length=50)
    commercial_auto_endorsement_other = models.TextField()

    VehicleYear = models.CharField(max_length=4, blank=True)
    VehicleMake = models.CharField(max_length=100, blank=True)
    VehicleModel = models.CharField(max_length=100, blank=True)
    VehicleVIN = models.CharField(max_length=17, blank=True)
    VehicleBodyType = models.CharField(max_length=50, blank=True)

    GaragingAddressLine1 = models.CharField(max_length=100)
    GaragingAddressLine2 = models.CharField(max_length=100, blank=True)
    GaragingAddressCity = models.CharField(max_length=60)
    GaragingAddressState = models.CharField(max_length=60)
    GaragingAddressPostal = models.CharField(max_length=20)

    DescribeVehicleUse = models.TextField(blank=True)
    IfLiverySeatingCapacity = models.CharField(max_length=50, blank=True)
    RadiusOfOperation = models.CharField(max_length=100, blank=True)
    AdditionalLiverySeating = models.CharField(max_length=50, blank=True)

    LiabilityCoverage = models.CharField(max_length=50, blank=True)
    UninsuredMotoristCoverage = models.CharField(max_length=50, blank=True)
    MedicalPaymentCoverage = models.CharField(max_length=50, blank=True)
    ComprehensiveDeductible = models.CharField(max_length=50, blank=True)
    CollisionDeductible = models.CharField(max_length=50, blank=True)
    RentalReimbursement = models.CharField(max_length=50, blank=True)
    FullGlassCoverage = models.CharField(max_length=10, blank=True)
    AttachedEquipment = models.CharField(max_length=10, blank=True)
    LoanOrLease = models.CharField(max_length=20, blank=True)

    # --- Remove Vehicle ---
    RemoveVehicleYear = models.CharField(max_length=4, blank=True)
    RemoveVehicleMake = models.CharField(max_length=100, blank=True)
    RemoveVehicleModel = models.CharField(max_length=100, blank=True)
    RemoveVehicleVIN = models.CharField(max_length=17, blank=True)

    # --- Driver ---
    DriverFirstName = models.CharField(max_length=100, blank=True)
    DriverLastName = models.CharField(max_length=100, blank=True)
    DriverMaritalStatus = models.CharField(max_length=20, blank=True)
    DriverSex = models.CharField(max_length=20, blank=True)
    DriverDOB = models.DateField(null=True, blank=True)
    DriverDateLicensed = models.DateField(null=True, blank=True)
    DriverLicenseState = models.CharField(max_length=50)
    DriverLicenseNumber = models.CharField(max_length=100, blank=True)
    DriverYearsLicensed = models.CharField(max_length=10, blank=True)

    # --- Remove Driver ---
    RemoveDriverFirstName = models.CharField(max_length=100, blank=True)
    RemoveDriverLastName = models.CharField(max_length=100, blank=True)

    # --- Other ---
    OtherEndorsementDescription = models.TextField()
    UploadSupportingDocuments = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'policy_endorsementrequest'


class WOSPayrollChange(models.Model):
    endorsement_request = models.ForeignKey(
        EndorsementRequest, on_delete=models.CASCADE, related_name='wos_payroll_changes'
    )

    TypeOfChange = models.CharField(max_length=255)
    State = models.CharField(max_length=5)
    LOC = models.CharField(max_length=255, blank=True)
    ClassCode = models.CharField(max_length=255, blank=True)
    NumberOfFTE = models.IntegerField(null=True, blank=True)
    NumberOfPTE = models.IntegerField(null=True, blank=True)
    EstimatedPayroll = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    class Meta:
        managed = False
        db_table = 'policy_wospayrollchange'


class AssociatedPayrollChange(models.Model):
    endorsement_request = models.ForeignKey(
        EndorsementRequest, on_delete=models.CASCADE, related_name='associated_payroll_changes'
    )

    type_of_change = models.CharField(max_length=255)
    class_code = models.CharField(max_length=100)
    number_of_fte = models.IntegerField(null=True, blank=True)
    number_of_pte = models.IntegerField(null=True, blank=True)
    estimated_annual_payroll = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    class Meta:
        managed = False
        db_table = 'policy_associatedpayrollchange'


class PayrollClassCodeChange(models.Model):
    endorsement_request = models.ForeignKey(
        EndorsementRequest, on_delete=models.CASCADE, related_name='payroll_class_codes'
    )

    type_of_change = models.CharField(max_length=255)
    state = models.CharField(max_length=50)
    location = models.CharField(max_length=100)
    class_code = models.CharField(max_length=100)
    number_of_fte = models.IntegerField()
    number_of_pte = models.IntegerField()
    estimated_annual_payroll = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    class Meta:
        managed = False
        db_table = 'policy_payrollclasscodechange'


class OfficerChange(models.Model):
    endorsement_request = models.ForeignKey(
        EndorsementRequest, on_delete=models.CASCADE, related_name='officer_changes'
    )

    include_exclude = models.CharField(max_length=20)
    officer_name = models.CharField(max_length=255)
    ownership_percentage = models.CharField(max_length=20)
    officer_title = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'policy_officerchange'


class DriverVehicle(models.Model):
    endorsement_request = models.ForeignKey(
        EndorsementRequest, on_delete=models.CASCADE, related_name='driver_vehicles'
    )

    year = models.CharField(max_length=4)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    vin = models.CharField(max_length=17)

    class Meta:
        managed = False
        db_table = 'policy_drivervehicle'


class EndorsementFormConfig(models.Model):
    activity_code = models.CharField(max_length=255,unique=True)
    email = models.EmailField(blank=True,null=True)
    type = models.CharField(max_length=100,blank=True,null=True)
    who_owner_code = models.CharField(max_length=50,blank=True,null=True,)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Endorsement Form Configuration"
        verbose_name_plural = "Endorsement Form Configurations"
        ordering = ["activity_code"]
        managed = False
        db_table = 'policy_endorsementformconfig'

    def __str__(self):
        return self.activity_code
