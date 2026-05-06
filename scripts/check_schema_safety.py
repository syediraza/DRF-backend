#!/usr/bin/env python
"""Fail-fast guard that arc-backend can never own or mutate the database schema.

ARC (the legacy monolith) is the single source of truth for models, migrations
and the physical schema. arc-backend shares the same database for reads/writes
but must NEVER create or apply migrations.

This script verifies, and exits non-zero if any of the following is violated:

  1. Migrations are disabled for every first-party app (MIGRATION_MODULES -> None).
  2. The ExistingSchemaSafetyRouter is installed in DATABASE_ROUTERS.
  3. Every first-party concrete (non-proxy) model declares ``managed = False``
     and an explicit ``db_table``.
  4. ``makemigrations --check`` detects no pending schema changes.

Run locally:    python scripts/check_schema_safety.py
Run in CI:      see .github/workflows/schema-safety.yml
"""
import io
import os
import sys

# Make the project importable regardless of the current working directory.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import django
from django.core.management import call_command


def main() -> int:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    # The model layer must load without external services; a dummy key is fine
    # because this command never opens a database connection.
    os.environ.setdefault("SECRET_KEY", "schema-safety-check")
    django.setup()

    from django.apps import apps
    from django.conf import settings

    errors: list[str] = []

    first_party = getattr(settings, "FIRST_PARTY_APP_LABELS", frozenset())
    if not first_party:
        errors.append("settings.FIRST_PARTY_APP_LABELS is empty or undefined.")

    # 1. Migrations disabled for every first-party app.
    migration_modules = getattr(settings, "MIGRATION_MODULES", {})
    for label in sorted(first_party):
        if label not in migration_modules or migration_modules[label] is not None:
            errors.append(
                f"MIGRATION_MODULES must map first-party app '{label}' to None "
                f"(got {migration_modules.get(label, 'MISSING')!r})."
            )

    # 2. Safety router installed.
    routers = list(getattr(settings, "DATABASE_ROUTERS", []))
    if "config.db_router.ExistingSchemaSafetyRouter" not in routers:
        errors.append(
            "config.db_router.ExistingSchemaSafetyRouter must be present in "
            f"DATABASE_ROUTERS (got {routers!r})."
        )

    # 3. Every first-party concrete model is managed=False with explicit db_table.
    for model in apps.get_models():
        meta = model._meta
        if meta.app_label not in first_party:
            continue
        if meta.proxy:
            continue
        if meta.managed:
            errors.append(f"{meta.label} must set managed = False.")
        # original_attrs reflects what the source Meta declared explicitly,
        # so this catches models relying on Django's implicit default table name.
        if "db_table" not in meta.original_attrs:
            errors.append(f"{meta.label} must declare an explicit db_table in Meta.")

    # 4. makemigrations must detect no changes.
    out = io.StringIO()
    try:
        call_command(
            "makemigrations",
            check=True,
            dry_run=True,
            skip_checks=True,
            verbosity=1,
            stdout=out,
            stderr=out,
        )
    except SystemExit as exc:
        if exc.code not in (0, None):
            errors.append(
                "`makemigrations --check` reported pending schema changes. "
                "Schema changes must be made in the ARC repository.\n"
                + out.getvalue().strip()
            )

    if errors:
        sys.stderr.write("SCHEMA SAFETY CHECK FAILED:\n")
        for err in errors:
            sys.stderr.write(f"  - {err}\n")
        return 1

    print("Schema safety check passed: arc-backend cannot create or modify the database schema.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
