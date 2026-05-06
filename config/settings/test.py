"""
Test settings.

Runtime settings lock the database down hard (shared schema owned by ARC):
the safety router denies migrations for every app except token_blacklist, and
MIGRATION_MODULES is None for all first-party apps. That is correct for prod but
makes an isolated test database impossible — the built-in auth/contenttypes/
sessions tables (which the RBAC FKs and User model depend on) would never be
created.

This module points the database at an ephemeral in-memory SQLite DB and removes
those locks for the test run ONLY. First-party apps still have no migrations and
their models are still ``managed = False``, so ``migrate`` creates only the
Django built-in tables; the unmanaged RBAC/User tables are created explicitly by
``apps.access_control.tests._schema``.
"""

from .base import *  # noqa

DEBUG = False

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Re-enable migrations for built-in apps (base.py disables them for first-party
# labels via {label: None}). First-party apps ship no migration files and their
# models are managed=False, so this only resurrects the Django built-ins.
MIGRATION_MODULES = {}


# Only the Django infrastructure apps the RBAC/User FKs depend on may be built
# into the throwaway test DB. Every first-party app is denied so that
# create_test_db's --run-syncdb never tries to create the large legacy schema
# (which has unresolved cross-app relations under these relaxed settings). The
# unmanaged core.User + access_control tables are created explicitly by
# apps.access_control.tests._schema instead.
_TEST_INFRA_APPS = frozenset({
    'auth', 'contenttypes', 'sessions', 'admin', 'token_blacklist',
})


class TestSchemaRouter:
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return app_label in _TEST_INFRA_APPS


DATABASE_ROUTERS = ['config.settings.test.TestSchemaRouter']

# Deterministic, instant invalidation in tests.
ARC_ACCESS_CONTROL = {
    'LEGACY_STAFF_FULL_ACCESS': True,
    'CACHE_PERMISSIONS_TTL': 60,
    'LOG_SENSITIVE_ACTIONS': True,
}

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Capture onboarding/invite emails in mail.outbox instead of sending.
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Deliver onboarding emails in tests so outbox assertions remain valid (the
# disabled path is exercised explicitly via override_settings).
SEND_ONBOARDING_EMAILS = True
