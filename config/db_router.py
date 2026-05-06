from django.conf import settings


class ExistingSchemaSafetyRouter:
    """Protect ARC's business schema while allowing Django infrastructure migrations.

    The legacy ARC monolith is the single source of truth for all *business*
    models, migrations and physical tables. arc-backend connects to the same
    database to read and write rows through the ORM, but it must never create,
    alter or drop business tables/columns.

    ``allow_migrate`` enforces this with three rules, in order:

      1. Hard deny every first-party ARC app (``FIRST_PARTY_APP_LABELS``). This is
         the business-schema protection and has no exception.
      2. Allow only the explicit Django *infrastructure* allowlist below — the
         apps required for authentication and JWT token blacklisting.
      3. Default deny everything else.

    Combined with ``managed = False`` on every first-party model and
    ``MIGRATION_MODULES = {label: None}`` for every first-party app, the business
    schema remains fully locked. The allowlist exists solely so arc-backend can
    create the JWT ``token_blacklist`` tables (and apply the already-applied
    auth/contenttypes migrations as no-ops) against the shared database.
    """

    # Django infrastructure apps arc-backend is permitted to migrate.
    INFRASTRUCTURE_APPS = frozenset({
        'token_blacklist',
    })

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        # 1. Business schema is owned exclusively by ARC — never migrate it.
        if app_label in getattr(settings, 'FIRST_PARTY_APP_LABELS', frozenset()):
            return False
        # 2. Permit only the explicit Django infrastructure allowlist.
        if app_label in self.INFRASTRUCTURE_APPS:
            return True
        # 3. Default deny anything else.
        return False
