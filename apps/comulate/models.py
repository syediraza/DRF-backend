from django.db import models


class ComulateTriage(models.Model):
    StatementName = models.CharField(max_length=255, blank=True, null=True)
    StatementTotal = models.DecimalField(decimal_places=2, max_digits=10, blank=True, null=True)
    CarrierName = models.CharField(max_length=255, blank=True, null=True)
    CarrierLookupCode = models.CharField(max_length=12, blank=True, null=True)
    UploadedAt = models.DateField(blank=True, null=True)
    ImportedAt = models.DateField(blank=True, null=True)
    AccountingMonth = models.CharField(max_length=7, blank=True, null=True)
    Uploader = models.CharField(max_length=255, blank=True, null=True)
    Importer = models.CharField(max_length=255, blank=True, null=True)
    Assignee = models.CharField(max_length=255, blank=True, null=True)
    PolicyNumber = models.CharField(max_length=120, blank=True, null=True)
    Client = models.CharField(max_length=255, blank=True, null=True)
    Line = models.CharField(max_length=255, blank=True, null=True)
    Rate = models.DecimalField(decimal_places=2, max_digits=10, blank=True, null=True)
    Commission = models.DecimalField(decimal_places=2, max_digits=10, blank=True, null=True)
    Premium = models.DecimalField(decimal_places=2, max_digits=10, blank=True, null=True)
    DueDate = models.DateField(blank=True, null=True)
    EffectiveDate = models.DateField(blank=True, null=True)
    TransactionCode = models.CharField(max_length=60, blank=True, null=True)
    URL = models.CharField(max_length=255, blank=True, null=True)
    Comments = models.CharField(max_length=255, blank=True, null=True)
    Tags = models.CharField(max_length=255, blank=True, null=True)
    Hash = models.CharField(max_length=255, blank=True, null=True)
    Status = models.CharField(max_length=10, blank=True, null=True)
    Message = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'comulate_comulatetriage'
