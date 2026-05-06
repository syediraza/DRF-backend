from django.db import models
from apps.core.models import Account


class EpicSDKConfiguration(models.Model):
    Account = models.ForeignKey(Account, on_delete=models.CASCADE)
    Token = models.CharField(max_length=120)
    Database = models.CharField(max_length=20)
    Host = models.CharField(max_length=120)
    EndpointURL = models.CharField(max_length=200)
    UserCode = models.CharField(max_length=12)
    DatalakeInstance = models.CharField(max_length=25, null=True, blank=True)
    GoogleProjectID = models.CharField(max_length=25, null=True, blank=True)
    GoogleJSONFilename = models.CharField(max_length=60, null=True, blank=True)
    GoogleJSONFile = models.TextField(null=True, blank=True)
    Active = models.BooleanField(default=False)

    @property
    def list_record(self):
        return "%s: %s" % (self.Database, self.Host)

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'epic_epicsdkconfiguration'


class SOAPAction(models.Model):
    Action = models.CharField(max_length=60)
    URL = models.CharField(max_length=300)
    Endpoint = models.CharField(max_length=300, default='/v2022_01')

    @property
    def list_record(self):
        return f"{self.Action} : {self.URL} : {self.Endpoint}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'epic_soapaction'


class DatabaseConnection(models.Model):
    Account = models.ForeignKey(Account, on_delete=models.CASCADE)
    Host = models.CharField(max_length=120)
    Name = models.CharField(max_length=30)
    User = models.CharField(max_length=30)
    Password = models.CharField(max_length=60)

    @property
    def list_record(self):
        return f"{self.Account.Name} : {self.Name}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'epic_databaseconnection'
