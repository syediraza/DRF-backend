from django.db import models


# Create your models here.
class Contact(models.Model):
    AccountAddressFlag = models.BooleanField(null=True, blank=True)
    AccountID = models.IntegerField(null=True, blank=True)
    AccountType = models.CharField(max_length=10, null=True, blank=True)
    AddressDescription = models.CharField(max_length=120, null=True, blank=True)
    BillingFlag = models.BooleanField(null=True, blank=True)
    BusinessName = models.CharField(max_length=120, null=True, blank=True)
    Comments = models.CharField(max_length=600, null=True, blank=True)
    ContactID = models.IntegerField(null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    FirstName = models.CharField(max_length=120, null=True, blank=True)
    FormalHeading = models.CharField(max_length=120, null=True, blank=True)
    InFormalHeading = models.CharField(max_length=120, null=True, blank=True)
    LastName = models.CharField(max_length=120, null=True, blank=True)
    MailingFlag = models.BooleanField(null=True, blank=True)
    MainBusinessContact = models.BooleanField(null=True, blank=True)
    MiddleName = models.CharField(max_length=120, null=True, blank=True)
    Prefix = models.CharField(max_length=10, null=True, blank=True)
    PrimaryContact = models.BooleanField(null=True, blank=True)
    SiteID = models.IntegerField(null=True, blank=True)
    Suffix = models.CharField(max_length=10, null=True, blank=True)
    Timestamp = models.DateTimeField(null=True, blank=True)
    PersonGUID = models.CharField(max_length=120, null=True, blank=True)
    SyncStatus = models.BooleanField(null=True, blank=True)
    SyncTimestamp = models.DateTimeField(null=True, blank=True)
    SyncMessage = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_contact'


class Address(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    City = models.CharField(max_length=120, null=True, blank=True)
    CountryCode = models.CharField(max_length=3, null=True, blank=True)
    County = models.CharField(max_length=120, null=True, blank=True)
    StateOrProvinceCode = models.CharField(max_length=2, null=True, blank=True)
    Street1 = models.CharField(max_length=120, null=True, blank=True)
    Street2 = models.CharField(max_length=120, null=True, blank=True)
    Street3 = models.CharField(max_length=120, null=True, blank=True)
    ZipOrPostalCode = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_address'


class BusinessIndividualOption(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_businessindividualoption'


class BusinessInfo(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    BusinessTypeCode = models.CharField(max_length=10, null=True, blank=True)
    BusinessTypeOtherDescription = models.CharField(max_length=120, null=True, blank=True)
    CreditBureauIDNumber = models.CharField(max_length=120, null=True, blank=True)
    CreditBureauNameCode = models.CharField(max_length=30, null=True, blank=True)
    CreditBureauOtherDescription = models.CharField(max_length=120, null=True, blank=True)
    DUNS = models.CharField(max_length=30, null=True, blank=True)
    DateBusinessStarted = models.DateField(null=True, blank=True)
    ELTOEmployerTypeCode = models.CharField(max_length=30, null=True, blank=True)
    ELTOExemptStatusCode = models.CharField(max_length=30, null=True, blank=True)
    NAICS = models.CharField(max_length=10, null=True, blank=True)
    NatureOfBusinessCode = models.CharField(max_length=30, null=True, blank=True)
    NatureOfBusinessOtherDescription = models.CharField(max_length=30, null=True, blank=True)
    NumberManagersMembers = models.CharField(max_length=30, null=True, blank=True)
    SIC = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_businessinfo'


class CategoryOption(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    OptionName = models.CharField(max_length=20, null=True, blank=True)
    Value = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_categoryoption'


class ContactInfo(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    BillingContactMethod = models.CharField(max_length=30, null=True, blank=True)
    ContactVia = models.CharField(max_length=60, null=True, blank=True)
    Email1 = models.CharField(max_length=120, null=True, blank=True)
    Email1Description = models.CharField(max_length=120, null=True, blank=True)
    Email2 = models.CharField(max_length=120, null=True, blank=True)
    Email2Description = models.CharField(max_length=120, null=True, blank=True)
    Language = models.CharField(max_length=120, null=True, blank=True)
    MarketingContactMethod = models.CharField(max_length=30, null=True, blank=True)
    Phone1CallPermission = models.CharField(max_length=20, null=True, blank=True)
    Phone1Description = models.CharField(max_length=120, null=True, blank=True)
    Phone1Extension = models.CharField(max_length=10, null=True, blank=True)
    Phone1Number = models.CharField(max_length=16, null=True, blank=True)
    Phone1NumberType = models.CharField(max_length=16, null=True, blank=True)
    Phone2CallPermission = models.CharField(max_length=20, null=True, blank=True)
    Phone2Description = models.CharField(max_length=120, null=True, blank=True)
    Phone2Extension = models.CharField(max_length=10, null=True, blank=True)
    Phone2Number = models.CharField(max_length=16, null=True, blank=True)
    Phone2NumberType = models.CharField(max_length=16, null=True, blank=True)
    Phone3CallPermission = models.CharField(max_length=20, null=True, blank=True)
    Phone3Description = models.CharField(max_length=120, null=True, blank=True)
    Phone3Extension = models.CharField(max_length=10, null=True, blank=True)
    Phone3Number = models.CharField(max_length=16, null=True, blank=True)
    Phone3NumberType = models.CharField(max_length=16, null=True, blank=True)
    Phone4CallPermission = models.CharField(max_length=20, null=True, blank=True)
    Phone4Description = models.CharField(max_length=120, null=True, blank=True)
    Phone4Extension = models.CharField(max_length=10, null=True, blank=True)
    Phone4Number = models.CharField(max_length=16, null=True, blank=True)
    Phone4NumberType = models.CharField(max_length=16, null=True, blank=True)
    Phone5CallPermission = models.CharField(max_length=20, null=True, blank=True)
    Phone5Description = models.CharField(max_length=120, null=True, blank=True)
    Phone5Extension = models.CharField(max_length=10, null=True, blank=True)
    Phone5Number = models.CharField(max_length=16, null=True, blank=True)
    Phone5NumberType = models.CharField(max_length=16, null=True, blank=True)
    ServicingContactMethod = models.CharField(max_length=16, null=True, blank=True)
    Website = models.CharField(max_length=120, null=True, blank=True)
    WebsiteDescription = models.CharField(max_length=120, null=True, blank=True)
    Phone1CountryCode = models.CharField(max_length=6, null=True, blank=True)
    Phone2CountryCode = models.CharField(max_length=6, null=True, blank=True)
    Phone3CountryCode = models.CharField(max_length=6, null=True, blank=True)
    Phone4CountryCode = models.CharField(max_length=6, null=True, blank=True)
    Phone5CountryCode = models.CharField(max_length=6, null=True, blank=True)
    MarketingOptInEmail = models.BooleanField(null=True, blank=True)
    MarketingOptInFax = models.BooleanField(null=True, blank=True)
    MarketingOptInMail = models.BooleanField(null=True, blank=True)
    MarketingOptInPhone = models.BooleanField(null=True, blank=True)
    MarketingOptInSMS = models.BooleanField(null=True, blank=True)
    Phone1SMS = models.BooleanField(null=True, blank=True)
    Phone2SMS = models.BooleanField(null=True, blank=True)
    Phone3SMS = models.BooleanField(null=True, blank=True)
    Phone4SMS = models.BooleanField(null=True, blank=True)
    Phone5SMS = models.BooleanField(null=True, blank=True)
    MarketingOptInThirdParty = models.BooleanField(null=True, blank=True)
    ConversationalSMS = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_contactinfo'


class DriverValue(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    AccidentPreventionCourseDate = models.DateField(null=True, blank=True)
    CommercialExperienceBeganDate = models.DateField(null=True, blank=True)
    DateLicensed = models.DateField(null=True, blank=True)
    DateLicensedMA = models.DateField(null=True, blank=True)
    DriverTraining = models.CharField(max_length=60, null=True, blank=True)
    DriverType = models.CharField(max_length=30, null=True, blank=True)
    DriversLicenseNumber = models.CharField(max_length=30, null=True, blank=True)
    GoodStudent = models.CharField(max_length=30, null=True, blank=True)
    StateLicensed = models.CharField(max_length=2, null=True, blank=True)
    StudentOver100MilesFlag = models.BooleanField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_drivervalue'


class EmployerValue(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    DateHired = models.DateField(null=True, blank=True)
    Department = models.CharField(max_length=30, null=True, blank=True)
    EmployerAddressDescription = models.CharField(max_length=30, null=True, blank=True)
    EmployerAddressFlag = models.BooleanField(null=True, blank=True)
    EmployerName = models.CharField(max_length=120, null=True, blank=True)
    Occupation = models.CharField(max_length=120, null=True, blank=True)
    Title = models.CharField(max_length=120, null=True, blank=True)
    YearsWithPriorEmployer = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_employervalue'


class EmployerAddress(models.Model):
    EmployerValue = models.ForeignKey(EmployerValue, on_delete=models.CASCADE, null=True, blank=True)
    City = models.CharField(max_length=120, null=True, blank=True)
    CountryCode = models.CharField(max_length=3, null=True, blank=True)
    County = models.CharField(max_length=120, null=True, blank=True)
    StateOrProvinceCode = models.CharField(max_length=2, null=True, blank=True)
    Street1 = models.CharField(max_length=120, null=True, blank=True)
    Street2 = models.CharField(max_length=120, null=True, blank=True)
    Street3 = models.CharField(max_length=120, null=True, blank=True)
    ZipOrPostalCode = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_employeraddress'


class IdentificationNumberItems(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_identificationnumberitems'


class IdentificationNumberItem(models.Model):
    IdentificationNumberItems = models.ForeignKey(IdentificationNumberItems, on_delete=models.CASCADE)
    Description = models.CharField(max_length=255, blank=True, null=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)
    TypeCode = models.CharField(max_length=10, null=True, blank=True)
    Value = models.CharField(max_length=60, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_identificationnumberitem'


class PersonalClassificationsValue(models.Model):
    Contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True)
    DateOfBirth = models.DateField(null=True, blank=True)
    Gender = models.CharField(max_length=30, null=True, blank=True)
    MaritalStatus = models.CharField(max_length=30, null=True, blank=True)
    SocialSecurityNumber = models.CharField(max_length=30, null=True, blank=True)
    SocialInsuranceNumber = models.CharField(max_length=30, null=True, blank=True)
    NationalInsuranceNumber = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_personalclassificationsvalue'


class Classifications(models.Model):
    PersonalClassificationsValue = models.ForeignKey(PersonalClassificationsValue, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_classifications'


class ClassificationItem(models.Model):
    Classifications = models.ForeignKey(Classifications, on_delete=models.CASCADE, null=True, blank=True)
    ClassificationType = models.CharField(max_length=60, null=True, blank=True)
    Flag = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'contact_classificationitem'


