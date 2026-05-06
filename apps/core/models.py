from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from django.utils.text import slugify
from PIALink.storages import PublicMediaStorage

from apps.broker.models import Broker

class User(AbstractUser):
    objects = UserManager()
    avatar = models.ImageField(blank=True, null=True, upload_to='media/user/images/')

    class Meta:
        managed = False
        db_table = 'core_user'


class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    EpicUsername = models.CharField(max_length=12, blank=True, null=True)

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}: {self.user.username} - {self.EpicUsername}'

    class Meta:
        managed = False
        db_table = 'core_employee'


class Role(models.Model):
    Name = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return self.Name

    class Meta:
        managed = False
        db_table = 'core_role'


class Account(models.Model):
    Name = models.CharField(max_length=120)

    def __str__(self):
        return self.Name

    class Meta:
        managed = False
        db_table = 'core_account'


class AccountUser(models.Model):
    User = models.ForeignKey(User, on_delete=models.CASCADE)
    Account = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.User} : {self.Account}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'core_accountuser'


class AffiliateUser(models.Model):
    User = models.OneToOneField(User, on_delete=models.CASCADE)
    Affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    Role = models.ForeignKey(Role, on_delete=models.CASCADE, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.User} : {self.Affiliate} : {self.Role}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'core_affiliateuser'


class ContactCategories(models.Model):
    Category = models.CharField(max_length=120, null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    Order = models.IntegerField(null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Category}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'core_contactcategories'


class ContactType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        managed = False
        db_table = 'core_contacttype'

class CorporateContact(models.Model):
    Category = models.ForeignKey(ContactCategories, on_delete=models.DO_NOTHING, null=True, blank=True )
    Description = models.CharField(max_length=120, null=True, blank=True)
    Types = models.ManyToManyField(ContactType, blank=True)
    Name = models.CharField(max_length=120, null=True, blank=True)
    EmailAddress = models.CharField(max_length=120, null=True, blank=True)
    Title = models.CharField(max_length=60, null=True, blank=True)
    PhoneNumber = models.CharField(max_length=30, null=True, blank=True)
    Headshot = models.ImageField(blank=True, null=True, upload_to='media/contacts/headshots/')

    @property
    def list_record(self):
        types_list = ", ".join(type.name for type in self.Types.all())
        return f"{self.Category} : {self.Description} : {self.Title} : {types_list}"

    def __str__(self):
        return self.list_record

    class Meta:
        managed = False
        db_table = 'core_corporatecontact'


class GuideCategory(models.Model):
    Category = models.CharField(max_length=120, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Category}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Guide Categories"
        managed = False
        db_table = 'core_guidecategory'


class GuideEntry(models.Model):
    Category = models.ForeignKey(GuideCategory, on_delete=models.DO_NOTHING, null=True, blank=True)
    Type = models.CharField(max_length=30, null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    Guide = models.TextField(null=True, blank=True)
    Ordering = models.IntegerField(null=True, blank=True)
    LastUpdated = models.DateTimeField(auto_now=True)
    LastUpdatedBy = models.ForeignKey(User, on_delete=models.DO_NOTHING, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Category}: {self.Type} : {self.Description}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Guide Entries"
        managed = False
        db_table = 'core_guideentry'


class FormCategory(models.Model):
    Category = models.CharField(max_length=120, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Category}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Form Categories"
        managed = False
        db_table = 'core_formcategory'


class FormSubCategory(models.Model):
    Category = models.ForeignKey(FormCategory, on_delete=models.DO_NOTHING, null=True)
    SubCategory = models.CharField(max_length=120, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.SubCategory}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Form SubCategories"
        ordering = ['SubCategory']
        managed = False
        db_table = 'core_formsubcategory'


class CustomForm(models.Model):
    Title = models.CharField(max_length=120, null=True, blank=True)
    Description = models.CharField(max_length=120, null=True, blank=True)
    Type = models.CharField(max_length=30, null=True, blank=True, choices=[('Jotform', 'Jotform'), ('Link', 'Link')])
    TypeID = models.CharField(max_length=120, null=True, blank=True)
    FormSubCategories = models.ManyToManyField(FormSubCategory, blank=True)
    URL = models.CharField(max_length=240, null=True, blank=True)

    @property
    def list_record(self):
        return f"{self.Title}: {self.Type} : {self.TypeID} : {self.URL}"

    def __str__(self):
        return self.list_record

    class Meta:
        verbose_name_plural = "Custom Forms"
        managed = False
        db_table = 'core_customform'


class OAuthToken(models.Model):
    token = models.TextField()
    refresh_token = models.TextField()
    token_uri = models.URLField()
    client_id = models.CharField(max_length=255)
    client_secret = models.CharField(max_length=255)

    def is_valid(self):
        return bool(self.token and self.refresh_token)

    def __str__(self):
        return f"OAuth Token for Client ID {self.client_id}"

    class Meta:
        verbose_name = "OAuth Token"
        verbose_name_plural = "OAuth Tokens"
        managed = False
        db_table = 'core_oauthtoken'


class InstanceSetting(models.Model):
    key = models.CharField(max_length=120)
    value = models.CharField(max_length=255)

    def __str__(self):
        return f'{self.key} - {self.value}'

    class Meta:
        verbose_name = "Instance Setting (DO NOT MODIFY)"
        verbose_name_plural = "Instance Settings (DO NOT MODIFY)"
        managed = False
        db_table = 'core_instancesetting'


class QuickLink(models.Model):
    ICON_CHOICES = [
        ('AnnualExpo', 'Annual Expo'),
        ('CommercialLines', 'Commercial Lines'),
        ('GolfTourney', 'Golf Tourney'),
        ('IndustryInsights', 'Industry Insights'),
        ('IndustryUpdates', 'Industry Updates'),
        ('MeetTheTeam', 'Meet the Team'),
        ('PersonalLines', 'Personal Lines'),
        ('ServiceRequests', 'Services Requests'),
        ('SocialMedia', 'Social Media'),
        ('TotalClients', 'Total Clients'),
        ('TotalPolicies', 'Total Policies'),
        ('TotalPremium', 'Total Premium'),
        ('TotalRevenue', 'Total Revenue'),
        ('UpcomingEvents', 'Upcoming Events'),
        ('UpcomingWebinar', 'Upcoming Webinar'),
        ('Webinar', 'Webinar'),
        ('WebinarRecap', 'Webinar Recap')
    ]
    Name = models.CharField(max_length=100)
    Action = models.CharField(max_length=100, blank=True, null=True)
    URL = models.URLField()
    Icon = models.CharField(max_length=100, choices=ICON_CHOICES)
    ExpireAt = models.DateTimeField(blank=True, null=True)

    def __str_(self):
        return f'{self.key}'
    
    class Meta:
        verbose_name_plural = "Quick Links"
        managed = False
        db_table = 'core_quicklink'


class ServiceChargeCategory(models.Model):
    category = models.CharField(max_length=120, unique=True)  # Enforce unique categories

    def __str__(self):
        return self.category

    class Meta:
        managed = False
        db_table = 'core_servicechargecategory'


class ServiceChargeDefinition(models.Model):
    category = models.ForeignKey(ServiceChargeCategory, on_delete=models.CASCADE)
    type = models.CharField(max_length=120)  # e.g., "MVR Report", "Data Request"
    subtype = models.CharField(max_length=120, blank=True, null=True) # e.g., "Standard", "Premium"
    cost = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ('category', 'type', 'subtype')  # Ensure unique definitions
        managed = False
        db_table = 'core_servicechargedefinition'

    def __str__(self):
        return f"{self.category} - {self.type} - {self.subtype or 'Default'} - ${self.cost}"


class AffiliateServiceCharge(models.Model):  # Better name reflects usage
    affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE)
    service_definition = models.ForeignKey(ServiceChargeDefinition, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(default=timezone.now)  # Record when the charge occurred
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    # Optional: Add fields to track specific details related to the service charge,
    #           such as quantity, or any relevant IDs (e.g., related policy ID)

    def __str__(self):
        return f"{self.affiliate} - {self.service_definition} - {self.timestamp}"

    class Meta:
        managed = False
        db_table = 'core_affiliateservicecharge'


class ActivityClickHistory(models.Model):
    ActivityID = models.IntegerField()
    User = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    Affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"Activity {self.ActivityID} clicked by {self.User or self.Affiliate}"

    class Meta:
        managed = False
        db_table = 'core_activityclickhistory'


class MediaCategory(models.Model):
    Name = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.Name}"

    class Meta:
        verbose_name_plural = "Media Categories"
        managed = False
        db_table = 'core_mediacategory'


class MediaSubCategory(models.Model):
    MediaCategory = models.ForeignKey(MediaCategory, on_delete=models.CASCADE)
    Name = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.Name}"

    class Meta:
        verbose_name_plural = "Media Sub Categories"
        managed = False
        db_table = 'core_mediasubcategory'


class Media(models.Model):
    Name = models.CharField(max_length=120)
    Description = models.CharField(max_length=255, null=True, blank=True)
    URL = models.URLField()
    Active = models.BooleanField(default=True)
    Order = models.IntegerField(null=True, blank=True)
    MediaSubCategory = models.ForeignKey(MediaSubCategory, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"{self.Name} - {self.MediaSubCategory.MediaCategory.Name} - {self.MediaSubCategory.Name}"

    class Meta:
        verbose_name_plural = "Media"
        ordering = ['Order']
        managed = False
        db_table = 'core_media'


class NeedCarrier(models.Model):
    Affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    User = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    CarrierName = models.CharField(max_length=255)
    NAICCode = models.CharField(max_length=20, null=True, blank=True)
    UploadedDocument = models.FileField(upload_to='uploads/carrier_documents/', null=True, blank=True)
    Timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.CarrierName} - {self.Affiliate or self.User}"
    
    class Meta:
        verbose_name_plural = "Need Carrier Add"
        managed = False
        db_table = 'core_needcarrier'

class UserRequest(models.Model):
    REQUEST_CHOICES = [
        ('add', 'Add User'),
        ('edit', 'Edit User'),
        ('remove', 'Remove User'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_FULFILLED = 'fulfilled'
    STATUS_EXPIRED = 'expired'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_FULFILLED, 'Fulfilled'),
        (STATUS_EXPIRED, 'Expired'),
    ]

    Affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    User = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    RequestType = models.CharField(max_length=10, choices=REQUEST_CHOICES)

    AffiliateUserEmail = models.EmailField(blank=True, null=True)

    FirstName = models.CharField(max_length=255, blank=True, null=True)
    LastName = models.CharField(max_length=255, blank=True, null=True)
    Email = models.EmailField(blank=True, null=True)
    Role = models.CharField(max_length=255, blank=True, null=True)
    Title = models.CharField(max_length=255, blank=True, null=True)
    Phone = models.CharField(max_length=20, blank=True, null=True)
    Notes = models.TextField(blank=True, null=True)

    Timestamp = models.DateTimeField(default=timezone.now)

    # --- Approval workflow (reviewed here in the Global Admin Portal) ---
    Status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )
    # NB: the ``User`` field above shadows the model name in this class body,
    # so these FKs must reference the model by label string.
    ReviewedBy = models.ForeignKey(
        'core.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_user_requests',
    )
    ReviewedAt = models.DateTimeField(null=True, blank=True)
    RejectionReason = models.TextField(blank=True, null=True)
    CreatedUser = models.ForeignKey(
        'core.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_from_requests',
    )
    InviteTokenHash = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    InviteTokenExpiresAt = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.RequestType.title()} Request by {self.User or 'Unknown'}"

    class Meta:
        verbose_name_plural = "User Requests"
        managed = False
        db_table = 'core_userrequest'

class Webinar(models.Model):
    Name = models.CharField(max_length=120)
    Description = models.CharField(max_length=255, null=True, blank=True)
    URL = models.URLField()
    Active = models.BooleanField(default=True)
    Order = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.Name}"

    class Meta:
        verbose_name_plural = "Webinar"
        ordering = ['Order']
        managed = False
        db_table = 'core_webinar'

class ProductCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        managed = False
        db_table = 'core_productcategory'

class Product(models.Model):
    logo = models.ImageField(upload_to='page-builder/product_logos/', storage=PublicMediaStorage(), blank=True, null=True)
    title = models.CharField(max_length=255)
    short_description = models.TextField(blank=True)
    categories = models.ManyToManyField(ProductCategory, related_name='products', blank=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    slug = models.SlugField(max_length=255, unique=True, help_text="This slug should match the static page URL")
    html = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    Affiliates = models.ManyToManyField(Broker, related_name='products', blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.slug:
            original_slug = self.slug
            counter = 1
            while Product.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        managed = False
        db_table = 'core_product'
    
class UserSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    device = models.CharField(max_length=100, blank=True)
    browser = models.CharField(max_length=100, blank=True)
    platform = models.CharField(max_length=100, blank=True)
    login_time = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def session_duration(self):
        if self.logout_time:
            return self.logout_time - self.login_time
        return None

    def __str__(self):
        return f"{self.user.username} - {self.session_key}"

    class Meta:
        managed = False
        db_table = 'core_usersession'


class UserActionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="action_logs")
    session = models.ForeignKey(UserSession, on_delete=models.CASCADE, related_name="action_logs", null=True, blank=True)
    action = models.CharField(max_length=255)  # e.g., "Viewed Client", "Exported Excel"
    description = models.TextField(blank=True, null=True)
    path = models.CharField(max_length=255, blank=True, null=True)
    method = models.CharField(max_length=10, blank=True, null=True)
    status_code = models.PositiveSmallIntegerField(blank=True, null=True)
    url_name = models.CharField(max_length=120, blank=True, null=True)
    query_string = models.TextField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    referrer = models.CharField(max_length=500, blank=True, null=True)
    entity_type = models.CharField(max_length=60, blank=True, null=True)
    entity_id = models.CharField(max_length=80, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "User Action Logs"
        ordering = ['-timestamp']
        managed = False
        db_table = 'core_useractionlog'

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp}"


class MVRProcess(models.Model):
    STATUS_PENDING = "pending"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
    )

    affiliate = models.ForeignKey(Broker, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    driver_first_name = models.CharField(max_length=100)
    driver_last_name = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, null=True, blank=True)
    license_state = models.CharField(max_length=10, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    is_epic = models.BooleanField(default=False)

    order_id = models.CharField(max_length=100, blank=True, null=True)
    report_id = models.CharField(max_length=100, blank=True, null=True)

    order_response = models.JSONField(null=True, blank=True)
    status_response = models.JSONField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING
    )

    file_name = models.CharField(max_length=255, blank=True, null=True)
    file_path = models.TextField(blank=True, null=True)

    error_code = models.CharField(max_length=50, blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)

    activity = models.ForeignKey('activity.Activity', on_delete=models.SET_NULL, null=True, blank=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Fee charged for this MVR")

    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ("-created_at",)
        managed = False
        db_table = 'core_mvrprocess'

    def __str__(self):
        return f"MVR {self.driver_first_name} {self.driver_last_name} ({self.status})"


class PinnedModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pinned_models')
    app_label = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'app_label', 'model_name')
        verbose_name = "Pinned Model"
        verbose_name_plural = "Pinned Models"
        managed = False
        db_table = 'core_pinnedmodel'

    def __str__(self):
        return f"{self.user.username} pinned {self.app_label}.{self.model_name}"


class ChangelogVersion(models.Model):
    AUDIENCE_CHOICES = [
        ('all', 'All users'),
        ('admin', 'Admin only'),
    ]

    version = models.CharField(max_length=20, unique=True)
    release_date = models.DateField()
    published = models.BooleanField(default=True)
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default='all')

    class Meta:
        ordering = ['-release_date', '-id']
        managed = False
        db_table = 'core_changelogversion'

    def __str__(self):
        return f"{self.version} ({self.release_date})"


class ChangelogItem(models.Model):
    CATEGORY_CHOICES = [
        ('feature', 'Feature'),
        ('bugfix', 'Bugfix'),
        ('improvement', 'Improvement'),
        ('other', 'Other changes'),
    ]

    version = models.ForeignKey(
        ChangelogVersion,
        on_delete=models.CASCADE,
        related_name='items'
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['category', 'order']
        managed = False
        db_table = 'core_changelogitem'

    def __str__(self):
        return f"[{self.get_category_display()}] {self.description[:50]}"
