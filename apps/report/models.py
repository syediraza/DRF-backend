from django.db import models
from apps.core.models import Account as Account
from apps.core.models import User


# Create your models here.
class ReportSQL(models.Model):
    Account = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, blank=True)
    ReportName = models.CharField(max_length=120)
    SQL = models.TextField()
    CreatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='ReportCreator')
    CreatedOn = models.DateTimeField(auto_now_add=True)
    UpdatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='ReportUpdater')
    UpdatedOn = models.DateTimeField(auto_now_add=True)

    @property
    def list_record(self):
        return f"{self.ReportName}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'report_reportsql'


class UnmatchedClaim(models.Model):
    User = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    Activity = models.ForeignKey('activity.Activity', on_delete=models.SET_NULL, null=True, blank=True)
    Affiliate = models.ForeignKey('broker.Broker', on_delete=models.SET_NULL, null=True, blank=True)
    ClientID = models.IntegerField(null=True, blank=True)
    PolicyID = models.IntegerField(null=True, blank=True) 
    AgencyName = models.CharField(max_length=255)
    ClientName = models.CharField(max_length=255)
    PolicyNumber = models.CharField(max_length=100)
    CarrierName = models.CharField(max_length=255)
    EffectiveDate = models.DateField(null=True, blank=True)
    ExpirationDate = models.DateField(null=True, blank=True)
    Notes = models.TextField(blank=True)
    ConfirmationEmail = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Unmatched Claim - {self.PolicyNumber} ({self.ClientName})"

    class Meta:
        managed = False
        db_table = 'report_unmatchedclaim'
