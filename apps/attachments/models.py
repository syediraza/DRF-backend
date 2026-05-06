import django
from django.db import models
from django.utils import timezone
from apps.client.models import Client


class ActiveAttachmentManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(IsInactive=False)

class Attachment(models.Model):
    AccountID = models.IntegerField(null=True, blank=True)
    AccountTypeCode = models.CharField(max_length=4, null=True, blank=True)
    AttachedDate = models.DateTimeField(default=django.utils.timezone.now)
    AttachmentID = models.IntegerField(null=True, blank=True)
    Comments = models.TextField(null=True, blank=True)
    Description = models.CharField(max_length=240, null=True, blank=True)
    EditedDate = models.DateTimeField(null=True, blank=True)
    Folder = models.CharField(max_length=30, null=True, blank=True)
    GeneratedByCode = models.CharField(max_length=30, null=True, blank=True)
    InactiveDate = models.DateTimeField(null=True, blank=True)
    IsInactive = models.BooleanField(null=True, blank=True)
    IsSystemGenerated = models.BooleanField(null=True, blank=True)
    ReceivedDate = models.DateTimeField(default=django.utils.timezone.now)
    SecurityAccessLevelCode = models.CharField(max_length=30, null=True, blank=True)
    SubFolder1 = models.CharField(max_length=30, null=True, blank=True)
    SubFolder2 = models.CharField(max_length=30, null=True, blank=True)
    Summary = models.CharField(max_length=240, null=True, blank=True)
    InsertedByCode = models.CharField(max_length=20, null=True, blank=True)
    UpdatedByCode = models.CharField(max_length=20, null=True, blank=True)
    ClientAccessExpireOnDate = models.DateTimeField(null=True, blank=True)
    ClientAccessible = models.BooleanField(null=True, blank=True, default=False)
    SubFolder3 = models.CharField(max_length=30, null=True, blank=True)
    SubFolder4 = models.CharField(max_length=30, null=True, blank=True)
    SubFolder5 = models.CharField(max_length=30, null=True, blank=True)
    AccessedDate = models.DateTimeField(null=True, blank=True)
    DoNotPurge = models.BooleanField(null=True, blank=True)
    DoNotPurgeExpireOnDate = models.DateTimeField(null=True, blank=True)
    EmployeeSignature = models.CharField(null=True, blank=True)
    ReplaceEmployeeSignature = models.BooleanField(null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)
    IsImportantPolicyDocument = models.BooleanField(null=True, blank=True)

    objects = ActiveAttachmentManager()
    all_objects = models.Manager() 

    class Meta:
        managed = False
        db_table = 'attachments_attachment'

class AgencyStructures(models.Model):
    Attachment = models.ForeignKey(Attachment, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'attachments_agencystructures'


class AgencyStructureItem(models.Model):
    AgencyStructures = models.ForeignKey(AgencyStructures, on_delete=models.CASCADE)
    AgencyCode = models.CharField(max_length=4)
    BranchCode = models.CharField(max_length=4)
    DepartmentCode = models.CharField(max_length=4, null=True, blank=True)
    ProfitCenterCode = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'attachments_agencystructureitem'


class AttachedTos(models.Model):
    Attachment = models.ForeignKey(Attachment, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'attachments_attachedtos'


class AttachedToItem(models.Model):
    AttachedTos = models.ForeignKey(AttachedTos, on_delete=models.CASCADE)
    AttachedToID = models.IntegerField(null=True, blank=True)
    AttachedToType = models.CharField(max_length=30, null=True, blank=True)
    Description = models.CharField(max_length=240, null=True, blank=True)
    Flag = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'attachments_attachedtoitem'


class Files(models.Model):
    Attachment = models.ForeignKey(Attachment, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'attachments_files'


class FileDetailItem(models.Model):
    Files = models.ForeignKey(Files, on_delete=models.CASCADE)
    Extension = models.CharField(max_length=10, null=True, blank=True)
    FileName = models.CharField(max_length=240, null=True, blank=True)
    Length = models.IntegerField(null=True, blank=True)
    TicketName = models.CharField(max_length=240, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'attachments_filedetailitem'

