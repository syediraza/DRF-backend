from urllib.parse import quote

from django.db.models import Q
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.broker.models import Broker
from apps.client.models import Client
from apps.company.models import Company
from apps.access_control import services
from apps.access_control.permissions import ADMIN_MANAGE_USERS
from apps.access_control.rest_permissions import HasFeaturePermission
from apps.core.models import Employee, User
from apps.policy.models import Policy


# Per-entity RBAC for global search: a result is returned only when the user
# holds the codename that guards that entity's detail route/viewset, so every
# result the caller sees is one they can actually open (no dead navigation).
# Client/Broker/Company/Policy reuse the SAME "<app_label>.<model>.view"
# codename HasFeaturePermission auto-derives for their viewsets (derived from
# _meta here so a model rename can never desync it); Users/Employees reuse the
# ADMIN_MANAGE_USERS feature codename their viewsets enforce.
def _view_perm(model):
    return f"{model._meta.app_label}.{model._meta.model_name}.view"


SEARCH_ENTITY_PERMISSIONS = {
    "client":   _view_perm(Client),
    "broker":   _view_perm(Broker),
    "company":  _view_perm(Company),
    "policy":   _view_perm(Policy),
    "user":     ADMIN_MANAGE_USERS,
    "employee": ADMIN_MANAGE_USERS,
}


MODEL_META = [
    ("clients",   "AccountName", "id"),
    ("brokers",   "AccountName", "id"),
    ("users",     "username",    "id"),
    ("employees", "EpicUsername", "id"),
    ("companies", "AccountName", "id"),
]

# Policies are OPT-IN via the ``include_policies`` query param so existing
# consumers (the Accounts module) are completely unaffected — when the flag is
# absent the request behaves exactly as before. Appended after the base models.
POLICY_META = ("policies", "PolicyNumber", "id")


class GlobalSearchAPIView(APIView):
    # Cross-model search APIView (no single model) — gated on baseline portal access.
    permission_classes = [HasFeaturePermission]
    access_permission = 'admin.view_portal'

    def _parse_date_filter(self, request):
        filters = {}
        for param, field in [("updated_after", "gte"), ("updated_before", "lte")]:
            val = request.query_params.get(param)
            if val:
                val = val.replace("Z", "+00:00")
                try:
                    from django.utils.dateparse import parse_datetime
                    dt = parse_datetime(val)
                    if dt:
                        if timezone.is_naive(dt):
                            dt = timezone.make_aware(dt)
                        filters[field] = dt
                except (TypeError, ValueError):
                    pass
        return filters

    def _build_querysets(self, query, date_filters, types=None, include_policies=False,
                         permitted_types=frozenset()):
        policy_qs = None
        if query:
            if len(query) < 2:
                return None
            client_qs = Client.objects.filter(
                Q(AccountName__icontains=query)
                | Q(BusinessName__icontains=query)
                | Q(ClientLookupCode__icontains=query)
                | Q(PrimaryContactEmail__icontains=query)
                | Q(PrimaryContactFirst__icontains=query)
                | Q(PrimaryContactLast__icontains=query)
            )
            broker_qs = Broker.objects.filter(
                Q(AccountName__icontains=query)
                | Q(BusinessName__icontains=query)
                | Q(LookupCode__icontains=query)
                | Q(PrimaryContactEmail__icontains=query)
                | Q(PrimaryContactFirst__icontains=query)
                | Q(PrimaryContactLast__icontains=query)
            )
            user_qs = User.objects.filter(
                Q(username__icontains=query)
                | Q(email__icontains=query)
                | Q(first_name__icontains=query)
                | Q(last_name__icontains=query)
            )
            employee_qs = Employee.objects.select_related("user").filter(
                Q(EpicUsername__icontains=query)
                | Q(user__username__icontains=query)
                | Q(user__email__icontains=query)
                | Q(user__first_name__icontains=query)
                | Q(user__last_name__icontains=query)
            )
            company_qs = Company.objects.filter(
                Q(AccountName__icontains=query)
                | Q(BusinessName__icontains=query)
                | Q(LookupCode__icontains=query)
                | Q(PrimaryContactEmail__icontains=query)
                | Q(PrimaryContactFirst__icontains=query)
                | Q(PrimaryContactLast__icontains=query)
            )
            if include_policies:
                policy_qs = Policy.objects.select_related("client").filter(
                    Q(PolicyNumber__icontains=query)
                    | Q(Description__icontains=query)
                    | Q(IssuingCompanyLookupCode__icontains=query)
                    | Q(PremiumPayableLookupCode__icontains=query)
                    | Q(client__AccountName__icontains=query)
                )
        else:
            client_qs = Client.objects.all()
            broker_qs = Broker.objects.all()
            user_qs = User.objects.all()
            employee_qs = Employee.objects.select_related("user").all()
            company_qs = Company.objects.all()
            if include_policies:
                policy_qs = Policy.objects.select_related("client").all()

        if date_filters:
            ts_filters = {}
            if "gte" in date_filters:
                ts_filters["Timestamp__gte"] = date_filters["gte"]
            if "lte" in date_filters:
                ts_filters["Timestamp__lte"] = date_filters["lte"]
            if ts_filters:
                client_qs = client_qs.filter(**ts_filters)
                broker_qs = broker_qs.filter(**ts_filters)
                company_qs = company_qs.filter(**ts_filters)
                if policy_qs is not None:
                    policy_qs = policy_qs.filter(**ts_filters)

            login_filters = {}
            if "gte" in date_filters:
                login_filters["last_login__gte"] = date_filters["gte"]
            if "lte" in date_filters:
                login_filters["last_login__lte"] = date_filters["lte"]
            if login_filters:
                user_qs = user_qs.filter(**login_filters)
                employee_login_filters = {}
                if "last_login__gte" in login_filters:
                    employee_login_filters["user__last_login__gte"] = login_filters["last_login__gte"]
                if "last_login__lte" in login_filters:
                    employee_login_filters["user__last_login__lte"] = login_filters["last_login__lte"]
                employee_qs = employee_qs.filter(**employee_login_filters)

        # RBAC is the security boundary: a user only receives results for entity
        # types they may view. The client `types` param is only a UI filter and
        # can never widen access — it can only narrow the permitted set further.
        # Applied unconditionally (a nulled queryset never hits the DB and keeps
        # the list positionally aligned with model_meta/serializers/counts).
        allowed = set(permitted_types)
        if types:
            allowed &= set(types)

        if "client" not in allowed:
            client_qs = Client.objects.none()
        if "broker" not in allowed:
            broker_qs = Broker.objects.none()
        if "user" not in allowed:
            user_qs = User.objects.none()
        if "employee" not in allowed:
            employee_qs = Employee.objects.none()
        if "company" not in allowed:
            company_qs = Company.objects.none()
        if policy_qs is not None and "policy" not in allowed:
            policy_qs = Policy.objects.none()

        result = [client_qs, broker_qs, user_qs, employee_qs, company_qs]
        if include_policies:
            result.append(policy_qs)
        return result

    def get(self, request):
        query = (request.query_params.get("q") or request.query_params.get("search") or "").strip()

        try:
            page = max(int(request.query_params.get("page", 1)), 1)
            per_page = min(max(int(request.query_params.get("per_page", 25)), 1), 100)
        except (TypeError, ValueError):
            page = 1
            per_page = 25

        ordering = request.query_params.get("ordering", "")
        types_param = request.query_params.get("types", "")
        types = [t.strip() for t in types_param.split(",") if t.strip()] if types_param else None
        include_policies = str(request.query_params.get("include_policies", "")).lower() in ("1", "true", "yes")

        date_filters = self._parse_date_filter(request)

        # Per-entity RBAC layered on top of the baseline admin.view_portal gate
        # (HasFeaturePermission): only include entity types the user may view, so
        # every returned result is one they can actually open. Superuser bypass
        # mirrors HasFeaturePermission; reuses the same permission service.
        user = request.user
        if services.is_true_superuser(user):
            permitted_types = set(SEARCH_ENTITY_PERMISSIONS)
        else:
            codenames = services.get_user_permission_codenames(user)
            permitted_types = {t for t, code in SEARCH_ENTITY_PERMISSIONS.items() if code in codenames}

        querysets = self._build_querysets(query, date_filters, types, include_policies, permitted_types)

        if querysets is None:
            empty_results = {"clients": [], "brokers": [], "users": [], "employees": [], "companies": []}
            if include_policies:
                empty_results["policies"] = []
            return Response({
                "query": query, "count": 0, "next": None, "previous": None,
                "results": empty_results,
                "all_results": [], "total": 0,
            })

        qs_list = list(querysets)
        # Base models are always present; policies are appended only when opted in,
        # so the default response shape is unchanged for existing consumers.
        model_meta = list(MODEL_META)
        serializers = [
            self._client_result, self._broker_result, self._user_result,
            self._employee_result, self._company_result,
        ]
        ACCOUNT_TYPE_MAP = {
            "client": "clients", "broker": "brokers", "user": "users",
            "employee": "employees", "company": "companies",
        }
        if include_policies:
            model_meta.append(POLICY_META)
            serializers.append(self._policy_result)
            ACCOUNT_TYPE_MAP["policy"] = "policies"

        if ordering:
            desc = ordering.startswith("-")
            order_key = ordering.lstrip("-")

            MAX_ORDERING_RESULTS = 10000
            all_records = []
            for (name, order_field, id_field), qs, serialize in zip(model_meta, qs_list, serializers):
                records = list(qs.order_by(order_field, id_field)[:MAX_ORDERING_RESULTS])
                all_records.extend([serialize(r) for r in records])

            all_records.sort(key=lambda r: (r.get(order_key) or "") or "", reverse=desc)

            total = len(all_records)
            start = (page - 1) * per_page
            end = min(start + per_page, total)
            all_results = all_records[start:end]

            results_map = {name: [] for name, _, _ in model_meta}
            for r in all_results:
                model_key = ACCOUNT_TYPE_MAP.get(r.get("account_type", ""))
                if model_key:
                    results_map[model_key].append(r)
        else:
            counts = [qs.count() for qs in qs_list]
            total = sum(counts)

            start = (page - 1) * per_page
            end = min(start + per_page, total)

            results_map = {name: [] for name, _, _ in model_meta}
            all_results = []

            remaining_start = start
            remaining_needed = end - start

            for (name, order_field, id_field), qs, count, serialize in zip(
                model_meta, qs_list, counts, serializers
            ):
                if remaining_needed <= 0:
                    break

                if remaining_start >= count:
                    remaining_start -= count
                    continue

                slice_start = remaining_start
                slice_size = min(remaining_needed, count - remaining_start)

                records = list(qs.order_by(order_field, id_field)[slice_start:slice_start + slice_size])
                serialized = [serialize(r) for r in records]

                results_map[name] = serialized
                all_results.extend(serialized)
                remaining_needed -= slice_size
                remaining_start = 0

        base_params = request.query_params.copy()
        next_params = base_params.copy()
        next_params["page"] = page + 1
        prev_params = base_params.copy()
        prev_params["page"] = page - 1

        return Response({
            "query": query,
            "count": total,
            "next": f"?{next_params.urlencode()}" if end < total else None,
            "previous": f"?{prev_params.urlencode()}" if page > 1 else None,
            "results": results_map,
            "all_results": all_results,
            "total": len(all_results),
        })

    def _client_result(self, client):
        return {
            "id": client.id,
            "account_type": "client",
            "name": client.AccountName or client.BusinessName or f"Client #{client.id}",
            "business_name": client.BusinessName or "",
            "lookup_code": client.ClientLookupCode or "",
            "email": client.PrimaryContactEmail or "",
            "phone": client.PrimaryContactNumber or "",
            "contact_name": self._join_parts(client.PrimaryContactFirst, client.PrimaryContactLast),
            "status": "Prospect" if client.IsProspectFlag else "Active",
            "created_at": client.CreatedOn.isoformat() if client.CreatedOn else None,
            "updated_at": client.Timestamp.isoformat() if client.Timestamp else None,
            "href": f"/clients/{client.id}/profile",
        }

    def _broker_result(self, broker):
        return {
            "id": broker.id,
            "account_type": "broker",
            "name": broker.AccountName or broker.BusinessName or f"Broker #{broker.id}",
            "business_name": broker.BusinessName or "",
            "lookup_code": broker.LookupCode or "",
            "email": broker.PrimaryContactEmail or "",
            "phone": broker.PrimaryContactPhoneNumber or "",
            "contact_name": self._join_parts(broker.PrimaryContactFirst, broker.PrimaryContactLast),
            "status": broker.ActivationStatus or "",
            "created_at": broker.Timestamp.isoformat() if broker.Timestamp else None,
            "updated_at": broker.Timestamp.isoformat() if broker.Timestamp else None,
            "href": f"/affiliates/{broker.id}/profile",
        }

    def _user_result(self, user):
        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        return {
            "id": user.id,
            "account_type": "user",
            "name": full_name or user.username or f"User #{user.id}",
            "business_name": "",
            "lookup_code": user.username or "",
            "email": user.email or "",
            "phone": "",
            "contact_name": full_name,
            "status": "Active" if user.is_active else "Inactive",
            "created_at": user.date_joined.isoformat() if user.date_joined else None,
            "updated_at": user.last_login.isoformat() if user.last_login else None,
            "href": f"/users?search={quote(str(user.username or user.email or user.id))}",
        }

    def _employee_result(self, employee):
        user = employee.user
        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        return {
            "id": employee.id,
            "account_type": "employee",
            "name": full_name or user.username or employee.EpicUsername or f"Employee #{employee.id}",
            "business_name": "",
            "lookup_code": employee.EpicUsername or "",
            "email": user.email or "",
            "phone": "",
            "contact_name": full_name,
            "status": "Active" if user.is_active else "Inactive",
            "created_at": user.date_joined.isoformat() if user.date_joined else None,
            "updated_at": user.last_login.isoformat() if user.last_login else None,
            "href": f"/employees?search={quote(str(employee.EpicUsername or user.username or employee.id))}",
        }

    def _company_result(self, company):
        return {
            "id": company.id,
            "account_type": "company",
            "name": company.AccountName or company.BusinessName or f"Company #{company.id}",
            "business_name": company.BusinessName or "",
            "lookup_code": company.LookupCode or "",
            "email": company.PrimaryContactEmail or "",
            "phone": company.PrimaryContactPhoneNumber or "",
            "contact_name": self._join_parts(company.PrimaryContactFirst, company.PrimaryContactLast),
            "status": company.ActivationStatus or "",
            "created_at": company.Timestamp.isoformat() if company.Timestamp else None,
            "updated_at": company.Timestamp.isoformat() if company.Timestamp else None,
            "href": f"/companies/{company.id}/profile",
        }

    def _policy_result(self, policy):
        client = policy.client if policy.client_id else None
        client_name = (client.AccountName or client.BusinessName or "") if client else ""
        number = policy.PolicyNumber or ""
        return {
            "id": policy.id,
            "account_type": "policy",
            "name": policy.Description or (f"Policy {number}" if number else f"Policy #{policy.id}"),
            "business_name": client_name,
            "lookup_code": number,
            "email": "",
            "phone": "",
            "contact_name": client_name,
            "status": policy.StatusCode or "",
            "created_at": policy.CreatedOn.isoformat() if policy.CreatedOn else None,
            "updated_at": policy.Timestamp.isoformat() if policy.Timestamp else None,
            "href": f"/policies/{policy.id}/profile",
        }

    def _join_parts(self, *parts):
        return " · ".join(str(part) for part in parts if part)
