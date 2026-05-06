"""Query helpers for attachment API list performance."""

from django.db.models import Case, CharField, Exists, F, OuterRef, Q, Subquery, Value, When
from django.db.models.functions import Coalesce

from apps.activity.models import Activity
from apps.attachments.models import AttachedToItem, FileDetailItem
from apps.broker.models import Broker
from apps.client.models import Client
from apps.company.models import Company
from apps.policy.models import Policy


def _first_attached_subquery(field):
    return Subquery(
        AttachedToItem.objects.filter(AttachedTos__Attachment_id=OuterRef("pk"))
        .order_by("id")
        .values(field)[:1],
    )


def annotate_attachment_list_display(queryset):
    """
    Resolve display fields for attachment list rows.

    Uses the first AttachedToItem (Policy / Activity / Account) when present,
    otherwise falls back to AccountTypeCode / AccountID on the attachment.
    """
    item_policy_name = Subquery(
        Policy.objects.filter(PolicyID=OuterRef("_first_attached_id"))
        .annotate(
            display=Coalesce(
                F("PolicyNumber"),
                F("Description"),
                Value(""),
                output_field=CharField(),
            )
        )
        .values("display")[:1],
        output_field=CharField(),
    )
    item_activity_name = Subquery(
        Activity.objects.filter(ActivityID=OuterRef("_first_attached_id"))
        .annotate(
            display=Coalesce(
                F("Description"),
                F("ActivityCode"),
                Value(""),
                output_field=CharField(),
            )
        )
        .values("display")[:1],
        output_field=CharField(),
    )
    item_client_name = Subquery(
        Client.objects.filter(ClientID=OuterRef("_first_attached_id")).values("AccountName")[:1],
        output_field=CharField(),
    )
    item_broker_name = Subquery(
        Broker.objects.filter(BrokerID=OuterRef("_first_attached_id")).values("AccountName")[:1],
        output_field=CharField(),
    )
    item_company_name = Subquery(
        Company.objects.filter(CompanyID=OuterRef("_first_attached_id")).values("AccountName")[:1],
        output_field=CharField(),
    )

    account_client_name = Subquery(
        Client.objects.filter(ClientID=OuterRef("AccountID")).values("AccountName")[:1],
        output_field=CharField(),
    )
    account_broker_name = Subquery(
        Broker.objects.filter(BrokerID=OuterRef("AccountID")).values("AccountName")[:1],
        output_field=CharField(),
    )
    account_company_name = Subquery(
        Company.objects.filter(CompanyID=OuterRef("AccountID")).values("AccountName")[:1],
        output_field=CharField(),
    )

    file_name = Subquery(
        FileDetailItem.objects.filter(Files__Attachment_id=OuterRef("pk"))
        .order_by("id")
        .values("FileName")[:1],
        output_field=CharField(),
    )

    queryset = queryset.annotate(
        _first_attached_type=_first_attached_subquery("AttachedToType"),
        _first_attached_id=_first_attached_subquery("AttachedToID"),
        file_name=file_name,
        account_type_label=Case(
            When(AccountTypeCode="CUST", then=Value("Client")),
            When(AccountTypeCode="BROK", then=Value("Broker")),
            When(AccountTypeCode="COMP", then=Value("Company")),
            default=Coalesce(F("AccountTypeCode"), Value("")),
            output_field=CharField(),
        ),
    )

    has_item = Q(_first_attached_id__isnull=False)
    item_is_policy = Q(_first_attached_type__icontains="Policy")
    item_is_activity = Q(_first_attached_type__icontains="Activity")
    item_is_account = Q(_first_attached_type__icontains="Account")

    queryset = queryset.annotate(
        associated_to_name=Case(
            When(has_item & item_is_policy, then=item_policy_name),
            When(has_item & item_is_activity, then=item_activity_name),
            When(
                has_item & item_is_account,
                then=Coalesce(item_client_name, item_broker_name, item_company_name, Value("")),
            ),
            default=Coalesce(
                Case(
                    When(AccountTypeCode="CUST", then=account_client_name),
                    When(AccountTypeCode="BROK", then=account_broker_name),
                    When(AccountTypeCode="COMP", then=account_company_name),
                    default=Value(""),
                    output_field=CharField(),
                ),
                Value(""),
                output_field=CharField(),
            ),
            output_field=CharField(),
        ),
    )

    policy_for_item = Policy.objects.filter(PolicyID=OuterRef("_first_attached_id"))
    client_for_item = Client.objects.filter(ClientID=OuterRef("_first_attached_id"))
    broker_for_item = Broker.objects.filter(BrokerID=OuterRef("_first_attached_id"))
    company_for_item = Company.objects.filter(CompanyID=OuterRef("_first_attached_id"))

    return queryset.annotate(
        associated_to_type_label=Case(
            When(has_item & item_is_policy & Exists(policy_for_item), then=Value("Policy")),
            When(has_item & item_is_activity, then=Value("Activity")),
            When(has_item & item_is_account & Exists(client_for_item), then=Value("Client")),
            When(has_item & item_is_account & Exists(broker_for_item), then=Value("Broker")),
            When(has_item & item_is_account & Exists(company_for_item), then=Value("Company")),
            When(AccountTypeCode="CUST", then=Value("Client")),
            When(AccountTypeCode="BROK", then=Value("Broker")),
            When(AccountTypeCode="COMP", then=Value("Company")),
            default=Coalesce(F("_first_attached_type"), F("account_type_label"), Value("")),
            output_field=CharField(),
        ),
        broker_name=Coalesce(
            Case(
                When(has_item & item_is_account & Exists(broker_for_item), then=item_broker_name),
                default=Value(""),
                output_field=CharField(),
            ),
            Case(
                When(AccountTypeCode="BROK", then=account_broker_name),
                default=Value(""),
                output_field=CharField(),
            ),
            Value(""),
            output_field=CharField(),
        ),
    )
