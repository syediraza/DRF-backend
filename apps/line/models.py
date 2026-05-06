from django.db import models
import django
from apps.policy.models import Policy
from django.utils import timezone


class Line(models.Model):
    AgencyCommissionAmount = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    AgencyCommissionPercent = models.FloatField(null=True, blank=True)
    AgencyCommissionType = models.CharField(max_length=1, null=True, blank=True)
    AgreementID = models.IntegerField(null=True, blank=True)
    AnnualizedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    AnnualizedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    BilledCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    BilledPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    DefaultCommissionAgreement = models.BooleanField(null=True, blank=True)
    Downloaded = models.FloatField(null=True, blank=True)
    EstimatedCommission = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    EstimatedMonthlyCommission = models.FloatField(null=True, blank=True)
    EstimatedMonthlyPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    EstimatedMonthlyPremiumAsOfDate = models.DateTimeField(null=True, blank=True)
    EstimatedPremium = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    IssuingCompanyLookupCode = models.CharField(max_length=10, null=True, blank=True)
    IssuingLocationCode = models.CharField(max_length=2, null=True, blank=True)
    LineGUID = models.CharField(max_length=120, null=True, blank=True)
    LineID = models.IntegerField(null=True, blank=True)
    LineInformationLineID = models.IntegerField(null=True, blank=True)
    LineTypeCode = models.CharField(max_length=4, null=True, blank=True)
    LineTypeDescription = models.CharField(max_length=120, null=True, blank=True)
    PayableContractID = models.IntegerField(null=True, blank=True)
    PolicyID = models.IntegerField(null=True, blank=True)
    PremiumPayableLookupCode = models.CharField(max_length=10, null=True, blank=True)
    PremiumPayableTypeCode = models.CharField(max_length=2, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)
    RisksInsured = models.CharField(max_length=120, null=True, blank=True)
    RisksInsuredDescription = models.CharField(max_length=120, null=True, blank=True)
    StatusCode = models.CharField(max_length=10, null=True, blank=True)
    Timestamp = models.DateTimeField(null=True, blank=True, default=django.utils.timezone.now)
    TotalEligible = models.FloatField(null=True, blank=True)
    TotalEligibleDescription = models.CharField(max_length=120, null=True, blank=True)
    IgnoreAtLeastOnePrBrCommissionRequirement = models.BooleanField(null=True, blank=True)
    OverrideCommissionAgreementPercentageOrAmount = models.BooleanField(null=True, blank=True)
    PlanOptionName = models.CharField(max_length=60, null=True, blank=True)
    IgnoreLineStatusCodeOnUpdate = models.BooleanField(null=True, blank=True)
    PolicyDetailEngineID = models.IntegerField(null=True, blank=True)
    Policy = models.ForeignKey(Policy, on_delete=models.CASCADE, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)
    SyncMessage = models.TextField(null=True, blank=True)
    DatesChangedByAction = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_line'


class AgencyDefinedCategoryItems(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_agencydefinedcategoryitems'


class AgencyDefinedCodeItem(models.Model):
    AgencyDefinedCategoryItems = models.ForeignKey(AgencyDefinedCategoryItems, on_delete=models.CASCADE)
    ADCCategory = models.CharField(max_length=120, null=True, blank=True)
    ADCOption = models.CharField(max_length=120, null=True, blank=True)
    Flag = models.CharField(max_length=30, null=True, blank=True)
    AppliesTo = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_agencydefinedcodeitem'


class BillingModeOption(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=30, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_billingmodeoption'


class BillingValue(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)
    BillBrokerNet = models.BooleanField(null=True, blank=True)
    BillingPlan = models.CharField(max_length=30, null=True, blank=True)
    FinancedFlag = models.BooleanField(null=True, blank=True)
    InvoiceToAccountLookupCode = models.CharField(max_length=10, null=True, blank=True)
    InvoiceToAddressDescription = models.CharField(max_length=120, null=True, blank=True)
    InvoiceToContactID = models.IntegerField(null=True, blank=True)
    InvoiceToContactName = models.CharField(max_length=120, null=True, blank=True)
    InvoiceToDeliveryMethod = models.CharField(max_length=30, null=True, blank=True)
    InvoiceToEmail = models.CharField(max_length=120, null=True, blank=True)
    InvoiceToFaxCountryCode = models.CharField(max_length=2, null=True, blank=True)
    InvoiceToFaxExtension = models.CharField(max_length=10, null=True, blank=True)
    InvoiceToFaxNumber = models.CharField(max_length=12, null=True, blank=True)
    InvoiceToSiteID = models.CharField(max_length=30, null=True, blank=True)
    InvoiceToType = models.CharField(max_length=10, null=True, blank=True)
    LoanNumber = models.CharField(max_length=30, null=True, blank=True)
    TaxOptionCode = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_billingvalue'


class InvoiceToAddress(models.Model):
    BillingValue = models.ForeignKey(BillingValue, on_delete=models.CASCADE)
    City = models.CharField(max_length=120, null=True, blank=True)
    CountryCode = models.CharField(max_length=3, null=True, blank=True)
    County = models.CharField(max_length=60, null=True, blank=True)
    StateOrProvinceCode = models.CharField(max_length=2, null=True, blank=True)
    Street1 = models.CharField(max_length=120, null=True, blank=True)
    Street2 = models.CharField(max_length=120, null=True, blank=True)
    Street3 = models.CharField(max_length=120, null=True, blank=True)
    ZipOrPostalCode = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_invoicetoaddress'


class HistoryValue(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)
    Comments = models.TextField(null=True, blank=True)
    DateFirstWritten = models.DateTimeField(null=True, blank=True)
    BrokerOfRecordDate = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_historyvalue'


class ProducerBrokerCommissionsValue(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_producerbrokercommissionsvalue'


class Commissions(models.Model):
    ProducerBrokerCommissionsValue = models.ForeignKey(ProducerBrokerCommissionsValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_commissions'


class CommissionItem(models.Model):
    Commissions = models.ForeignKey(Commissions, on_delete=models.CASCADE)
    CommissionAmount = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    CommissionID = models.IntegerField(null=True, blank=True)
    CommissionPercent = models.FloatField(null=True, blank=True)
    CommissionType = models.CharField(max_length=1, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    LookupCode = models.CharField(max_length=10, null=True, blank=True)
    OrderNumber = models.IntegerField(null=True, blank=True)
    ProducerBrokerCode = models.CharField(max_length=4, null=True, blank=True)
    ProductionCredit = models.FloatField(null=True, blank=True)
    CommissionAgreementID = models.IntegerField(null=True, blank=True)
    ContractID = models.IntegerField(null=True, blank=True)
    ContractName = models.CharField(max_length=60, null=True, blank=True)
    ShareRevenueAgencyCode = models.CharField(max_length=4, null=True, blank=True)
    ShareRevenueAgencyID = models.IntegerField(null=True, blank=True)
    ShareRevenueAgencyName = models.CharField(max_length=120, null=True, blank=True)
    ShareRevenueBranchCode = models.CharField(max_length=4, null=True, blank=True)
    ShareRevenueBranchID = models.IntegerField(null=True, blank=True)
    ShareRevenueBranchName = models.CharField(max_length=120, null=True, blank=True)
    ShareRevenueDepartmentCode = models.CharField(max_length=4, null=True, blank=True)
    ShareRevenueDepartmentID = models.IntegerField(null=True, blank=True)
    ShareRevenueDepartmentName = models.CharField(max_length=120, null=True, blank=True)
    ShareRevenuePercent = models.FloatField(null=True, blank=True)
    ShareRevenueProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)
    ShareRevenueProfitCenterID = models.IntegerField(null=True, blank=True)
    ShareRevenueProfitCenterName = models.CharField(max_length=120, null=True, blank=True)
    PrBrLineCommissionAnnualized = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    PrBrLineCommissionEstimated = models.DecimalField(null=True, blank=True, decimal_places=2, max_digits=14)
    OverrideCommissionAgreementPercentageOrAmount = models.BooleanField(null=True, blank=True)
    UseCommissionAgreement = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_commissionitem'


class ProducerBrokerCommissionTermOption(models.Model):
    ProducerBrokerCommissionsValue = models.ForeignKey(ProducerBrokerCommissionsValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=30, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_producerbrokercommissiontermoption'


class ProducerBrokerScheduleTermItems(models.Model):
    ProducerBrokerCommissionsValue = models.ForeignKey(ProducerBrokerCommissionsValue, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_producerbrokerscheduletermitems'


class ServiceSummaries(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_servicesummaries'


class ServiceSummaryItem(models.Model):
    ServiceSummaries = models.ForeignKey(ServiceSummaries, on_delete=models.CASCADE)
    Action = models.CharField(max_length=20, null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    EffectiveDate = models.DateTimeField(null=True, blank=True)
    EnteredDate = models.DateTimeField(null=True, blank=True)
    ServiceSummaryID = models.IntegerField(null=True, blank=True)
    ServiceSummaryVersion = models.IntegerField(null=True, blank=True)
    Stage = models.CharField(max_length=12, null=True, blank=True)
    StageChangedDate = models.DateTimeField(null=True, blank=True)
    ChangedByName = models.CharField(max_length=240, null=True, blank=True)
    EnteredByName = models.CharField(max_length=240, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_servicesummaryitem'


class ServicingContacts(models.Model):
    Line = models.ForeignKey(Line, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'line_servicingcontacts'


class ServicingRoleItem(models.Model):
    ServicingContacts = models.ForeignKey(ServicingContacts, on_delete=models.CASCADE)
    Description = models.CharField(max_length=120, null=True, blank=True)
    EmployeeLookupCode = models.CharField(max_length=10, null=True, blank=True)
    Role = models.CharField(max_length=60, null=True, blank=True)
    Code = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_servicingroleitem'


class Driver(models.Model):
    BroadenedNoFault = models.BooleanField(default=False)
    CompanyDriverNumber = models.IntegerField(null=True, blank=True)
    DateOfBirth = models.DateTimeField(null=True, blank=True)
    DriveOtherCar = models.BooleanField(default=False)
    DriverID = models.IntegerField(null=True, blank=True)
    DriverLicenseNumber = models.CharField(max_length=20, null=True, blank=True)
    DriverNumber = models.IntegerField(null=True, blank=True)
    DriverTypeCode = models.CharField(max_length=60, null=True, blank=True)
    GenderCode = models.CharField(max_length=1, null=True, blank=True)
    HireDate = models.DateTimeField(null=True, blank=True)
    IsReadOnly = models.BooleanField(null=True, blank=True)
    LineID = models.IntegerField(null=True, blank=True)
    MaritalStatusCode = models.CharField(max_length=1, null=True, blank=True)
    Name = models.CharField(max_length=300, null=True, blank=True)
    SocialSecurityNumber = models.CharField(max_length=11, null=True, blank=True)
    StateLicensed = models.CharField(max_length=2, null=True, blank=True)
    Timestamp = models.DateTimeField(null=True, blank=True)
    UseVehicleID = models.IntegerField(null=True, blank=True)
    VehicleUsagePercentage = models.FloatField(null=True, blank=True)
    YearLicensed = models.IntegerField(null=True, blank=True)
    YearsExperience = models.IntegerField(null=True, blank=True)
    CarrierSubmissionID = models.IntegerField(null=True, blank=True)
    MarketingLineID = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_driver'


class Address(models.Model):
    Driver = models.ForeignKey(Driver, on_delete=models.CASCADE)
    City = models.CharField(max_length=120, null=True, blank=True)
    CountryCode = models.CharField(max_length=3, null=True, blank=True)
    County = models.CharField(max_length=120, null=True, blank=True)
    StateOrProvinceCode = models.CharField(max_length=2, null=True, blank=True)
    Street1 = models.CharField(max_length=240, null=True, blank=True)
    Street2 = models.CharField(max_length=240, null=True, blank=True)
    Street3 = models.CharField(max_length=240, null=True, blank=True)
    ZipOrPostalCode = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'line_address'
