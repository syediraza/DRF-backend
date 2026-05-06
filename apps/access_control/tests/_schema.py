"""
Test-only schema builder for unmanaged RBAC models.

WHY THIS EXISTS
---------------
Every RBAC model (and ``core.User``) is ``managed = False`` because ARC owns the
real schema. Django's test runner therefore never creates these tables in the
throwaway test database, and the project's safety router + ``MIGRATION_MODULES``
deliberately block migrations for them. Service tests that query/write
``AccessRole``/``UserAccessRole``/etc. would fail with "relation does not exist".

This helper uses ``connection.schema_editor()`` to create the needed tables in
the *test* database on demand. It is imported ONLY by tests — never by runtime
code — so it can never issue DDL against the shared production database. Use it
together with ``config.settings.test`` (which points DATABASES at an ephemeral
SQLite DB and relaxes the router/migration locks so the built-in auth tables the
FKs depend on get created normally).

No precedent for unmanaged-model test tables exists in arc-backend, so this is
the first such helper.
"""

from django.contrib.auth import get_user_model
from django.db import connection

from apps.access_control.models import (
    AccessAuditLog,
    AccessRole,
    AccessRolePermission,
    FeaturePermission,
    ImpersonationSession,
    UserAccessRole,
)
from apps.broker.models import Broker
from apps.core.models import InstanceSetting, Role, UserRequest

# Dependency order: FK targets before the models that reference them.
# ``core.User`` is created first because the RBAC FKs point at it. ``Broker`` is
# created before ``UserRequest`` because the latter FKs to it (SQLite requires
# the parent table to exist once foreign-key enforcement is on, even for NULLs).
_MODELS_IN_DEP_ORDER = [
    get_user_model(),
    Broker,
    Role,
    FeaturePermission,
    AccessRole,
    AccessRolePermission,
    UserAccessRole,
    AccessAuditLog,
    ImpersonationSession,
    UserRequest,
    InstanceSetting,
]


def create_access_control_schema():
    """Create any missing RBAC/User tables in the current (test) database."""
    existing = set(connection.introspection.table_names())
    with connection.schema_editor() as editor:
        for model in _MODELS_IN_DEP_ORDER:
            if model._meta.db_table not in existing:
                editor.create_model(model)


def drop_access_control_schema():
    """Drop the tables created by :func:`create_access_control_schema`."""
    existing = set(connection.introspection.table_names())
    with connection.schema_editor() as editor:
        for model in reversed(_MODELS_IN_DEP_ORDER):
            if model._meta.db_table in existing:
                editor.delete_model(model)
