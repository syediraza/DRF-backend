"""Query helpers for policy API list performance."""

from django.db.models import CharField, F, IntegerField, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce

from apps.broker.models import Broker
from apps.client.models import Client, RelationshipItem


def annotate_policy_list_names(queryset):
    """
    Annotate client_name and broker_name for policy list using ORM only.

    Resolves the client once per row (FK or AccountID), then broker via
    direct FK, epic_broker_id, or affiliate relationship.
    """
    resolved_client_id = Coalesce(
        F("client_id"),
        Subquery(
            Client.objects.filter(ClientID=OuterRef("AccountID")).values("id")[:1],
            output_field=IntegerField(),
        ),
        output_field=IntegerField(),
    )

    client_name_by_account = Subquery(
        Client.objects.filter(ClientID=OuterRef("AccountID")).values("AccountName")[:1],
        output_field=CharField(),
    )

    queryset = queryset.annotate(
        resolved_client_id=resolved_client_id,
        client_name=Coalesce(
            F("client__AccountName"),
            client_name_by_account,
            Value(""),
            output_field=CharField(),
        ),
    )

    broker_via_client_fk = Subquery(
        Client.objects.filter(id=OuterRef("resolved_client_id")).values("broker__AccountName")[:1],
        output_field=CharField(),
    )

    broker_via_epic = Subquery(
        Client.objects.filter(
            id=OuterRef("resolved_client_id"),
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

    broker_via_relationship = Subquery(
        RelationshipItem.objects.filter(
            Relationships__CategoriesHistoryValue__Client_id=OuterRef("resolved_client_id"),
            RelatedAccountLookupCode__isnull=False,
        )
        .annotate(
            broker_name=Subquery(
                Broker.objects.filter(LookupCode=OuterRef("RelatedAccountLookupCode")).values(
                    "AccountName"
                )[:1],
                output_field=CharField(),
            )
        )
        .order_by("id")
        .values("broker_name")[:1],
        output_field=CharField(),
    )

    return queryset.annotate(
        broker_name=Coalesce(
            F("client__broker__AccountName"),
            broker_via_client_fk,
            broker_via_epic,
            broker_via_relationship,
            Value(""),
            output_field=CharField(),
        ),
    )
