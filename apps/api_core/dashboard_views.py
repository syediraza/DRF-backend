from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.activity.api.filters import ActivityFilterSet
from apps.activity.models import Activity
from apps.broker.models import Broker
from apps.client.api.permissions import IsGlobalAdminClientUser
from apps.client.models import Client
from apps.access_control.rest_permissions import HasFeaturePermission
from apps.client.models import Client
from apps.company.models import Company
from apps.core.models import Employee, User
from apps.policy.models import Policy


CARD_STYLES = {
    "clients": {
        "label": "Total Clients",
        "icon": "Users",
        "color": "text-blue-600 dark:text-blue-400",
        "bg": "bg-blue-50 dark:bg-blue-950/30",
    },
    "policies": {
        "label": "Total Policies",
        "icon": "Shield",
        "color": "text-emerald-600 dark:text-emerald-400",
        "bg": "bg-emerald-50 dark:bg-emerald-950/30",
    },
    "users": {
        "label": "Total Users",
        "icon": "Users",
        "color": "text-violet-600 dark:text-violet-400",
        "bg": "bg-violet-50 dark:bg-violet-950/30",
    },
    "activities": {
        "label": "Open Activities",
        "icon": "AlertCircle",
        "color": "text-amber-600 dark:text-amber-400",
        "bg": "bg-amber-50 dark:bg-amber-950/30",
    },
    "brokers": {
        "label": "Active Brokers",
        "icon": "Building2",
        "color": "text-cyan-600 dark:text-cyan-400",
        "bg": "bg-cyan-50 dark:bg-cyan-950/30",
    },
    "companies": {
        "label": "Insurance Carriers",
        "icon": "Globe",
        "color": "text-indigo-600 dark:text-indigo-400",
        "bg": "bg-indigo-50 dark:bg-indigo-950/30",
    },
    "employees": {
        "label": "Total Employees",
        "icon": "UserCheck",
        "color": "text-rose-600 dark:text-rose-400",
        "bg": "bg-rose-50 dark:bg-rose-950/30",
    },
    "urgent": {
        "label": "Urgent Activities",
        "icon": "AlertTriangle",
        "color": "text-red-600 dark:text-red-400",
        "bg": "bg-red-50 dark:bg-red-950/30",
    },
}



class DashboardSummaryAPIView(APIView):
    """Dashboard endpoint: system-wide scalar KPIs + charts only.

    Returns header counts, metric cards, sync summary, the two charts (policy_by_code,
    activity_priority) and a total_open_activities count. The data-table widgets are served by their
    OWN endpoints — Open Activities by GET /api/v1/activities/?status=open and Upcoming Renewals by
    GET /api/v1/policies/?expiration_date_from/to — so paging/sorting/searching a table never reloads
    this payload. (Recent Activity / Usage Analytics, if re-enabled later, should use the existing
    /api/v1/audit-log/ list route and a dedicated usage-analytics endpoint respectively — they are
    deliberately NOT part of this payload.)

    Replaces the former monolithic DashboardOverviewAPIView (~40 queries recomputed on every request,
    including duplicate counts and rows that now live in the reused list endpoints). The payload is
    computed fresh per request; a shared cache (e.g. Redis) can be layered on later if load warrants.
    """

    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.view_portal'


    def get(self, request):
        return Response(self._build_summary())

    def _build_summary(self):
        today = timezone.localdate()
        month_start = today.replace(day=1)
        previous_month_end = month_start - timedelta(days=1)
        previous_month_start = previous_month_end.replace(day=1)

        clients = Client.objects.all()
        policies = Policy.objects.all()
        users = User.objects.all()
        employees = Employee.objects.all()
        active_brokers = Broker.objects.exclude(ActivationStatus__iexact="Inactive")
        active_companies = Company.objects.exclude(ActivationStatus__iexact="Inactive")
        open_activities = self._open_activities_queryset()

        # Batch total + this-month + previous-month into ONE query per model via conditional counts,
        # and compute each base count exactly once. The old overview counted clients/policies/
        # active_brokers/open-activities TWICE each (header + metric_cards + total_open_activities).
        clients_agg = clients.aggregate(
            total=Count("id"),
            current=Count("id", filter=Q(CreatedOn__date__gte=month_start)),
            previous=Count("id", filter=Q(CreatedOn__date__gte=previous_month_start, CreatedOn__date__lt=month_start)),
        )
        policies_agg = policies.aggregate(
            total=Count("id"),
            current=Count("id", filter=Q(CreatedOn__date__gte=month_start)),
            previous=Count("id", filter=Q(CreatedOn__date__gte=previous_month_start, CreatedOn__date__lt=month_start)),
        )
        users_agg = users.aggregate(
            total=Count("id"),
            current=Count("id", filter=Q(date_joined__date__gte=month_start)),
            previous=Count("id", filter=Q(date_joined__date__gte=previous_month_start, date_joined__date__lt=month_start)),
        )
        employees_agg = employees.aggregate(
            total=Count("id"),
            current=Count("id", filter=Q(user__date_joined__date__gte=month_start)),
            previous=Count("id", filter=Q(user__date_joined__date__gte=previous_month_start, user__date_joined__date__lt=month_start)),
        )

        open_total = open_activities.count()
        urgent_total = open_activities.filter(Priority__iexact="Urgent").count()
        active_brokers_total = active_brokers.count()
        active_companies_total = active_companies.count()
        affiliate_brokers = active_brokers.filter(accountingvalue__CommissionPayable=True).distinct().count()
        carrier_brokers = active_brokers.filter(accountingvalue__CommissionPayable=False).distinct().count()

        metric_cards = [
            self._metric_card("clients", clients_agg["total"], clients_agg["current"], clients_agg["previous"], "vs last month"),
            self._metric_card("policies", policies_agg["total"], policies_agg["current"], policies_agg["previous"], "vs last month"),
            self._metric_card("users", users_agg["total"], users_agg["current"], users_agg["previous"], "vs last month"),
            self._count_card("activities", open_total, "pending across system", up=False),
            self._count_card("brokers", active_brokers_total, f"{affiliate_brokers} affiliate + {carrier_brokers} carrier"),
            self._count_card("companies", active_companies_total, "active companies"),
            self._metric_card("employees", employees_agg["total"], employees_agg["current"], employees_agg["previous"], "vs last month"),
            self._count_card("urgent", urgent_total, "need immediate attention", up=False),
        ]

        return {
            "generated_at": timezone.now(),
            "header": {
                "affiliate_count": active_brokers_total,
                "client_count": clients_agg["total"],
                "policy_count": policies_agg["total"],
            },
            "metric_cards": metric_cards,
            "sync_summary": [
                self._sync_row("Clients", clients, "SyncStatus", "ClientID"),
                self._sync_row("Policies", policies, "SyncStatus", "PolicyID"),
                self._sync_row("Brokers", Broker.objects.all(), "SyncStatus", "BrokerID"),
                self._sync_row("Companies", Company.objects.all(), None, "CompanyID"),
            ],
            "policy_by_code": self._policy_by_code(policies),
            "activity_priority": self._activity_priority(open_activities),
            "total_open_activities": open_total,
        }

    def _open_activities_queryset(self):
        # Single source of the "open activity" predicate: reuse ActivityFilterSet.filter_status so
        # this summary/chart/count, the Open Activities widget (GET /api/v1/activities/?status=open),
        # and the main Activities listing page share one definition and can never drift apart.
        return (
            ActivityFilterSet()
            .filter_status(Activity.objects.all(), "status", "open")
            .order_by("EnteredDate", "id")
        )

    def _metric_card(self, key, value, current_count, previous_count, detail):
        change_value = self._change_percent(current_count, previous_count)
        return {
            **CARD_STYLES[key],
            "key": key,
            "value": value,
            "change": f"{change_value:+.1f}%",
            "up": change_value >= 0,
            "detail": detail,
        }

    def _count_card(self, key, value, detail, up=True):
        return {
            **CARD_STYLES[key],
            "key": key,
            "value": value,
            "change": str(value),
            "up": up,
            "detail": detail,
        }

    def _change_percent(self, current_count, previous_count):
        if previous_count == 0:
            return 100.0 if current_count else 0.0
        return ((current_count - previous_count) / previous_count) * 100

    def _sync_row(self, entity, queryset, sync_field, external_id_field):
        total = queryset.count()
        if sync_field:
            synced = queryset.filter(**{sync_field: True}).count()
        else:
            synced = queryset.filter(**{f"{external_id_field}__isnull": False}).count()
        unsynced = total - synced
        sync_pct = round((synced / total) * 100) if total else 0
        return {
            "entity": entity,
            "total": total,
            "synced": synced,
            "unsynced": unsynced,
            "syncPct": sync_pct,
        }

    def _policy_by_code(self, policies):
        colors = {"NEW": "#3b82f6", "BOR": "#f59e0b", "REN": "#10b981", "OTHER": "#6b7280"}
        labels = {"NEW": "New Business", "BOR": "Broker of Record", "REN": "Renewals", "OTHER": "Other"}
        counts = dict(
            policies.values("StatusCode")
            .annotate(count=Count("id"))
            .values_list("StatusCode", "count")
        )
        normalized = {"NEW": 0, "BOR": 0, "REN": 0, "OTHER": 0}
        for raw_code, count in counts.items():
            code = (raw_code or "").upper()
            normalized[code if code in normalized else "OTHER"] += count
        return [
            {"status": labels[code], "code": code, "count": count, "color": colors[code]}
            for code, count in normalized.items()
        ]

    def _activity_priority(self, open_activities):
        colors = {"Urgent": "#ef4444", "High": "#f59e0b", "Normal": "#3b82f6", "Low": "#6b7280"}
        priority_counts = dict(
            open_activities.values("Priority")
            .annotate(count=Count("id"))
            .values_list("Priority", "count")
        )
        normalized = {"Urgent": 0, "High": 0, "Normal": 0, "Low": 0}
        for raw_priority, count in priority_counts.items():
            priority = (raw_priority or "Normal").title()
            if priority == "Medium":
                priority = "Normal"
            normalized[priority if priority in normalized else "Normal"] += count
        return [
            {"priority": priority, "count": count, "color": colors[priority]}
            for priority, count in normalized.items()
        ]
