from django.db import models
from django.utils import timezone
from apps.client.models import Client
from apps.policy.models import Policy
from apps.broker.models import Broker
from apps.company.models import Company
from apps.line.models import Line, CommissionItem


class BrokerCommission(models.Model):
    BrokerID = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'commissions_brokercommission'


class AgencyValue(models.Model):
    BrokerCommission = models.ForeignKey(BrokerCommission, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'commissions_agencyvalue'


class AllSelectedOption(models.Model):
    AgencyValue = models.ForeignKey(AgencyValue, on_delete=models.CASCADE)
    OptionName = models.CharField(max_length=10, blank=True, null=True)
    Value = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'commissions_allselectedoption'


class AgreementTypeValue(models.Model):
    pass

    class Meta:
        managed = False
        db_table = 'commissions_agreementtypevalue'


class TransactionType(models.Model):
    Type = models.CharField(max_length=30)
    TranslationLookup = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.Type}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Transaction Types"
        managed = False
        db_table = 'commissions_transactiontype'


class CommissionStatus(models.Model):
    Status = models.CharField(max_length=30)
    TranslationLookup = models.CharField(max_length=30)

    @property
    def list_record(self):
        return f"{self.Status}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Commission Statuses"
        managed = False
        db_table = 'commissions_commissionstatus'


class CommissionPayment(models.Model):
    PolicyID = models.IntegerField(blank=True, null=True)
    LineID = models.IntegerField(blank=True, null=True)
    CommissionID = models.IntegerField(blank=True, null=True)
    ClientID = models.IntegerField(blank=True, null=True)
    Policy = models.ForeignKey(Policy, on_delete=models.CASCADE, blank=True, null=True)
    Line = models.ForeignKey(Line, on_delete=models.CASCADE, blank=True, null=True)
    CommissionItem = models.ForeignKey(CommissionItem, on_delete=models.CASCADE, blank=True, null=True)
    TransactionType = models.ForeignKey(TransactionType, on_delete=models.DO_NOTHING, blank=True, null=True)
    TransactionDate = models.DateField(blank=True, null=True)
    Premium = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    CommissionPercent = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    AgencyCommission = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Statement = models.CharField(max_length=30, blank=True, null=True)
    PaymentDate = models.DateField(blank=True, null=True)
    InvoiceNumber = models.CharField(max_length=30, blank=True, null=True)
    CheckNumber = models.CharField(max_length=30, blank=True, null=True)
    BrokerCommission = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    PaymentMemo = models.CharField(max_length=30, blank=True, null=True)
    CalcCodeMemo = models.CharField(max_length=30, blank=True, null=True)
    CompanyID = models.IntegerField(blank=True, null=True)
    BrokerID = models.IntegerField(blank=True, null=True)
    ServiceFee = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    AccountingMonth = models.IntegerField(blank=True, null=True)
    AccountingYear = models.IntegerField(blank=True, null=True, default=2024)
    CommissionStatus = models.ForeignKey(CommissionStatus, on_delete=models.DO_NOTHING, blank=True, null=True)
    ClientName = models.CharField(max_length=120, blank=True, null=True)
    AffiliateID = models.IntegerField(blank=True, null=True)
    Affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, blank=True, null=True)

    @property
    def list_record(self):
        return f"{self.Policy}: {self.TransactionType}: {self.TransactionDate}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Commission Payments"
        managed = False
        db_table = 'commissions_commissionpayment'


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
        db_table = 'commissions_statementformat'


class CompanyMapping(models.Model):
    Company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    Broker = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    Format = models.ForeignKey(StatementFormat, on_delete=models.CASCADE)

    @property
    def list_record(self):
        return f"{self.Company}: {self.Format}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Company Mappings"
        managed = False
        db_table = 'commissions_companymapping'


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
        db_table = 'commissions_defaultmappingvalues'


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
        db_table = 'commissions_mappingvalue'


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
        db_table = 'commissions_mappingrule'


class ComulateTriage(models.Model):
    StatementName = models.TextField()
    StatementTotal = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Carrier = models.CharField(max_length=120, null=True, blank=True)
    CarrierLookupCode = models.CharField(max_length=12, null=True, blank=True)
    UploadedAt = models.DateField( null=True, blank=True)
    ImportedAt = models.DateField(null=True, blank=True)
    AccountingMonth = models.CharField(max_length=7, null=True, blank=True)
    Uploader = models.CharField(max_length=120, null=True, blank=True)
    Importer = models.CharField(max_length=120, null=True, blank=True)
    Assignee = models.CharField(max_length=120, null=True, blank=True)
    PolicyNumber = models.CharField(max_length=60, null=True, blank=True)
    ClientName = models.CharField(max_length=300, null=True, blank=True)
    Line = models.CharField(max_length=10, null=True, blank=True)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Commission = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    PremiumDueDate = models.DateField(null=True, blank=True)
    EffectiveDate = models.DateField(null=True, blank=True)
    TransactionCode = models.CharField(max_length=10, null=True, blank=True)
    URL = models.TextField(null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    Tags = models.TextField(null=True, blank=True)
    Policy = models.ForeignKey(Policy, on_delete=models.DO_NOTHING, null=True, blank=True)
    Client = models.ForeignKey(Client, on_delete=models.DO_NOTHING, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'commissions_comulatetriage'

class TransactionCode(models.Model):
    Code = models.CharField(max_length=10)
    Description = models.CharField(max_length=255)
    Status = models.CharField(max_length=60, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'commissions_transactioncode'