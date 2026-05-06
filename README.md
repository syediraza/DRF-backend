# DRF-backend: Deep Dive, Architecture & Design Study

This document serves as the technical handbook and architecture reference for the `DRF-backend` project. It covers the overall system design, database schema safety protocols, core functional modules, code-level examples, third-party integrations, and target areas for architectural improvement.

---

## 1. System Architecture & Design Philosophy

The project is structured as a **Django Rest Framework (DRF)** web API acting as a backend for a modern SPA. A key architectural trait is its **co-existence with a legacy monolith system named "ARC"**.

```mermaid
graph TD
    SPA[React/Vue Frontend SPA] -->|REST APIs / JWT| DRF[arc-backend Django API]
    ARC_Mono[ARC Legacy Monolith] -->|Owns Schema & Migrations| Shared_DB[(Shared PostgreSQL Database)]
    DRF -->|Read/Write ORM Access| Shared_DB
```

### Shared Database Ownership
The **ARC Monolith** is the sole owner of the database schema and migration history. The `arc-backend` (this repository) shares the database to read and write rows through the ORM, but it is strictly forbidden from creating, altering, or dropping tables.

---

## 2. Database Schema Safety Safeguards

To prevent developer mistakes or automated commands from altering the database schema, the system implements a multi-layered defense-in-depth model verified by `scripts/check_schema_safety.py`.

```mermaid
graph TD
    subgraph Django Config
        M[MIGRATION_MODULES = None]
        R[ExistingSchemaSafetyRouter]
        MF[Model Meta: managed = False]
    end
    subgraph Safety Script
        C[scripts/check_schema_safety.py]
    end
    C -->|Verifies| M
    C -->|Verifies| R
    C -->|Verifies| MF
    C -->|Runs| MM[makemigrations --check]
```

### Safe Guard Mechanisms
1. **Disabled Migrations (`MIGRATION_MODULES`)**:
   In `config/settings/base.py`, migrations for all first-party apps are set to `None`, making Django treat them as already in sync.
   ```python
   MIGRATION_MODULES = {label: None for label in FIRST_PARTY_APP_LABELS}
   ```
2. **Schema Router Restrictions (`ExistingSchemaSafetyRouter`)**:
   Located in `config/db_router.py`, the database router rejects all schema migrations targeting first-party apps.
   ```python
   def allow_migrate(self, db, app_label, model_name=None, **hints):
       if app_label in getattr(settings, 'FIRST_PARTY_APP_LABELS', frozenset()):
           return False  # Hard block on business schema alteration
       if app_label in self.INFRASTRUCTURE_APPS: # e.g. token_blacklist
           return True
       return False
   ```
3. **ORM Model Constraints (`managed = False`)**:
   Every first-party model (e.g. `User`, `Client`, `Policy`, `Activity`) is explicitly marked as unmanaged in its `Meta` configuration:
   ```python
   class Meta:
       managed = False
       db_table = 'core_client'
   ```

---

## 3. Core Modules & Workflows

### A. Onboarding & User Request Workflow (`apps/onboarding`)
Affiliate organizations submit requests to add, edit, or remove portal users. These requests are reviewed by global administrators in this backend.

```mermaid
sequenceDiagram
    participant Affiliate as Affiliate (in ARC)
    participant DB as Shared Database
    participant Admin as Admin Portal (DRF API)
    participant Mail as SMTP Service

    Affiliate->>DB: Creates UserRequest (Type: add, Status: pending)
    Admin->>DB: Reviews requests list via GET /api/onboarding/user-requests/
    Admin->>DB: Approves request via POST /api/onboarding/user-requests/{id}/approve/
    Note over DB: Services layer provisions User & AffiliateUser links
    DB->>Mail: Sends invite email with activation token hash
```

#### Code Example: Provisioning an Invited User on Approval
When an administrator approves an `add` request, `apps/onboarding/services.py` executes the following sequence:

```python
@transaction.atomic
def _approve_add(user_request, reviewer, request=None):
    email = (user_request.Email or "").strip()
    
    # 1. Create the base Django User with an unusable password
    user = User(
        username=_unique_username(email),
        email=email,
        first_name=user_request.FirstName or "",
        last_name=user_request.LastName or "",
        is_active=True,
    )
    user.set_unusable_password()  # Force the user to choose their password via the activation link
    user.save()

    # 2. Establish affiliate linkage & assign role group
    link_affiliate_user(
        user,
        affiliate_id=user_request.Affiliate_id,
        role_id=_resolve_role_id(user_request.Role),
    )
    _attach_role_group(user, user_request.Role)

    # 3. Mint secure invite activation token
    raw_token, token_hash = generate_invite_token()
    user_request.CreatedUser = user
    user_request.InviteTokenHash = token_hash
    user_request.InviteTokenExpiresAt = invite_expiry()
    user_request.Status = UserRequest.STATUS_APPROVED
    user_request.ReviewedBy = reviewer
    user_request.ReviewedAt = timezone.now()
    user_request.save()

    # 4. Dispatch Email
    send_invite_email(user_request, raw_token)
```

---

### B. Access Control & RBAC (`apps/access_control`)
Authorization enforces permission codenames matched with ARC’s access rights.

* **Union Authorization Model**: The user permissions represent a total union of all roles assigned to them.
* **Feature Flags**: Views require explicit feature codenames to be accessed.
* **View-Only Marker**: `access.view_only` is treated strictly as an informational marker. If another role grants add/change/delete capabilities, they combine additively (the view-only role never subtracts access).

#### Code Example: Endpoint Permission Guarding
```python
# apps/access_control/rest_permissions.py
class HasFeaturePermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if services.is_true_superuser(user):
            return True

        # Baseline portal entry gate
        if not services.user_can_access_admin_portal(user):
            return False

        # Resolve view's required permission codename
        required = self._resolve_codename(view, request)
        if not required:
            return False # Fail closed if view does not declare permission requirements

        # Assert user holds permission
        return services.user_has_permission(user, required)
```

---

### C. Client & Policy Management (`apps/client` & `apps/policy`)
These apps query, write, and index business units and insurance policies.

* **Client**: Holds agency lookup codes, primary contacts, and servicing contact groups.
* **Policy**: Maps to insurance policies (e.g. PolicyNumber, ExpirationDate, EstimatedPremium, and SyncStatus).
* **Optimization (Subqueries)**: Views avoid heavy `GROUP BY` and standard joins by utilizing Django `Subquery` annotations to compute related metrics (like policy counts), drastically reducing load times.

#### Code Example: Optimized Policy Count Query
```python
# apps/client/api/views.py
policy_count_subq = Coalesce(
    Subquery(
        Policy.objects.filter(client=OuterRef("pk"))
        .order_by()
        .values("client")
        .annotate(c=Count("*"))
        .values("c"),
        output_field=IntegerField(),
    ),
    0,
)
# Enables fast pagination counting by separating joins
return Client.objects.annotate(
    broker_name=broker_name_subq,
    policy_count=policy_count_subq,
)
```

---

### D. Activity Tracking & Submissions (`apps/activity`)
Tracks administrative changes and submissions originating from affiliate portals:

1. **`Activity`**: Tracks status changes, owners, priority levels, and file attachments mapped directly to Applied Epic activities.
2. **`ConciergeRequest`**: A multi-category request ticketing flow (e.g., merging duplicate accounts, billing issues, carrier password resets) that generates corresponding Epic activities behind the scenes.
3. **`PLAffiliateSubmission`**: Detailed forms storing homeowner structure details, driver records, coverages, and physical attributes to gather information for personal lines pricing.

---

## 5. Integration Components

| Integration | Technology / App | Primary Role / Responsibility |
| :--- | :--- | :--- |
| **Applied Epic** | `apps/epic` (SOAP XML SDK) | Syncs client attachments, driver details, and policy status updates directly with the agency management core system. |
| **Ask Kodiak** | Commercial Classification API | Synchronizes and categorizes commercial business classification groupings for insurance placements. |
| **BigQuery** | Google Cloud Client | Feeds transactional metrics and logs into analytical data warehouses for corporate dashboards. |
| **MVR Processor** | `core.MVRProcess` | Automates requests for Motor Vehicle Records, validates driver histories, and charges service fees. |

---

## 6. Areas for Architectural Improvement

To maximize performance, stability, and maintainability, the following target improvements should be considered:

### 1. Asynchronous Email Dispatching
* **Current State**: Onboarding approvals trigger synchronous SMTP dispatches (`send_invite_email`), which can block the API thread when the SMTP server is slow.
* **Target Design**: Dispatch transactional emails to an asynchronous background task runner (e.g. Celery, Django Q, or a thread pool worker).

### 2. Unified Caching Layer
* **Current State**: Permission cached timeouts default to a short `CACHE_PERMISSIONS_TTL = 60` because the monolith and the API do not share a cache backend.
* **Target Design**: Integrate a shared Redis cache database across both systems. Real-time permission changes in one process can invalidate the other's cache immediately, reducing DB loads.

### 3. Client ViewSet Query Partitioning
* **Current State**: Deep nested prefetch clauses fetch large volumes of sub-attributes in memory.
* **Target Design**: Segment massive child associations (like addresses, servicing contacts, and custom categories) into distinct endpoints (e.g. `GET /api/clients/{id}/addresses/`) to minimize payload overhead.

### 4. ORM Refactoring for Subqueries
* **Current State**: Certain views contain raw SQL strings (e.g., `broker_name_subq` using raw SELECT in `ClientViewSet`).
* **Target Design**: Refactor raw SQL subqueries into native Django ORM Subquery syntax using `OuterRef` and join descriptors, keeping logic database-engine agnostic.
