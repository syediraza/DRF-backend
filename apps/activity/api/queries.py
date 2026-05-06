"""Query helpers for activity API list performance."""

from django.db.models import Case, CharField, Exists, F, IntegerField, OuterRef, Q, Subquery, Value, When
from django.db.models.functions import Coalesce

from apps.activity.models import StatusOption
from apps.broker.models import Broker
from apps.client.models import Client, RelationshipItem
from apps.company.models import Company
from apps.policy.models import Policy


def annotate_activity_list_display(queryset):
    """
    Resolve human-readable associated entity and type for activity list rows.

    Uses AssociatedToType / AssociatedToID (Policy, Account→client/broker/company)
    with fallback to AccountTypeCode / AccountID for the owning account.
    """
    assoc_policy_name = Subquery(
        Policy.objects.filter(PolicyID=OuterRef("AssociatedToID"))
        .annotate(
            display=Coalesce(F("PolicyNumber"), F("Description"), Value("")),
        )
        .values("display")[:1],
        output_field=CharField(),
    )
    assoc_client_name = Subquery(
        Client.objects.filter(ClientID=OuterRef("AssociatedToID")).values("AccountName")[:1],
        output_field=CharField(),
    )
    assoc_broker_name = Subquery(
        Broker.objects.filter(BrokerID=OuterRef("AssociatedToID")).values("AccountName")[:1],
        output_field=CharField(),
    )
    assoc_company_name = Subquery(
        Company.objects.filter(CompanyID=OuterRef("AssociatedToID")).values("AccountName")[:1],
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

    status_label = Subquery(
        StatusOption.objects.filter(Activity_id=OuterRef("pk")).values("OptionName")[:1],
        output_field=CharField(),
    )

    assoc_is_policy = Q(AssociatedToType__icontains="Policy") & Q(AssociatedToID__isnull=False)
    assoc_is_account = Q(AssociatedToType__icontains="Account") & Q(AssociatedToID__isnull=False)

    queryset = queryset.annotate(
        status_label=status_label,
        account_type_label=Case(
            When(AccountTypeCode="CUST", then=Value("Client")),
            When(AccountTypeCode="BROK", then=Value("Broker")),
            When(AccountTypeCode="COMP", then=Value("Company")),
            default=Coalesce(F("AccountTypeCode"), Value("")),
            output_field=CharField(),
        ),
        associated_to_name=Case(
            When(assoc_is_policy, then=assoc_policy_name),
            When(
                assoc_is_account,
                then=Coalesce(
                    assoc_client_name,
                    assoc_broker_name,
                    assoc_company_name,
                    Value(""),
                ),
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

    client_for_assoc = Client.objects.filter(ClientID=OuterRef("AssociatedToID"))
    broker_for_assoc = Broker.objects.filter(BrokerID=OuterRef("AssociatedToID"))
    company_for_assoc = Company.objects.filter(CompanyID=OuterRef("AssociatedToID"))
    policy_for_assoc = Policy.objects.filter(PolicyID=OuterRef("AssociatedToID"))

    # Resolve the activity's owning client (Epic ClientID == AccountID, else AssociatedToID),
    # then that client's affiliate (broker) name via the SAME fallback chain the policy list uses
    # (direct broker FK -> epic_broker_id -> affiliate relationship lookup code). This mirrors the
    # dashboard's _client_affiliate_names so the dashboard Open Activities widget's affiliate column
    # keeps its meaning while becoming a real, server-sortable ordering_field. broker_name above only
    # resolves when the associated/owning account is itself a BROK, so it is blank for CUST activities.
    resolved_affiliate_client_id = Coalesce(
        Subquery(
            Client.objects.filter(ClientID=OuterRef("AccountID")).values("id")[:1],
            output_field=IntegerField(),
        ),
        Subquery(
            Client.objects.filter(ClientID=OuterRef("AssociatedToID")).values("id")[:1],
            output_field=IntegerField(),
        ),
        output_field=IntegerField(),
    )
    affiliate_via_client_fk = Subquery(
        Client.objects.filter(id=OuterRef("resolved_affiliate_client_id")).values("broker__AccountName")[:1],
        output_field=CharField(),
    )
    affiliate_via_epic = Subquery(
        Client.objects.filter(
            id=OuterRef("resolved_affiliate_client_id"),
            epic_broker_id__isnull=False,
        )
        .annotate(
            epic_broker_name=Subquery(
                Broker.objects.filter(BrokerID=OuterRef("epic_broker_id")).values("AccountName")[:1],
                output_field=CharField(),
            )
        )
        .values("epic_broker_name")[:1],
        output_field=CharField(),
    )
    affiliate_via_relationship = Subquery(
        RelationshipItem.objects.filter(
            Relationships__CategoriesHistoryValue__Client_id=OuterRef("resolved_affiliate_client_id"),
            RelatedAccountLookupCode__isnull=False,
        )
        .annotate(
            rel_broker_name=Subquery(
                Broker.objects.filter(LookupCode=OuterRef("RelatedAccountLookupCode")).values("AccountName")[:1],
                output_field=CharField(),
            )
        )
        .order_by("id")
        .values("rel_broker_name")[:1],
        output_field=CharField(),
    )

    queryset = queryset.annotate(
        associated_to_type_label=Case(
            When(assoc_is_policy & Exists(policy_for_assoc), then=Value("Policy")),
            When(assoc_is_account & Exists(client_for_assoc), then=Value("Client")),
            When(assoc_is_account & Exists(broker_for_assoc), then=Value("Broker")),
            When(assoc_is_account & Exists(company_for_assoc), then=Value("Company")),
            When(AccountTypeCode="CUST", then=Value("Client")),
            When(AccountTypeCode="BROK", then=Value("Broker")),
            When(AccountTypeCode="COMP", then=Value("Company")),
            default=Coalesce(F("AssociatedToType"), F("account_type_label"), Value("")),
            output_field=CharField(),
        ),
        broker_name=Coalesce(
            Case(
                When(assoc_is_account, then=assoc_broker_name),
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
        resolved_affiliate_client_id=resolved_affiliate_client_id,
    )
    return queryset.annotate(
        client_affiliate_name=Coalesce(
            affiliate_via_client_fk,
            affiliate_via_epic,
            affiliate_via_relationship,
            Value(""),
            output_field=CharField(),
        ),
    )
