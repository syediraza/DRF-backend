from django.apps import AppConfig


class AccessControlConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.access_control'
    # Explicit label so model db_table defaults / through-references resolve to
    # the exact identifiers ARC created (e.g. 'access_control_accessrole').
    label = 'access_control'
    verbose_name = 'Access Control (admin RBAC)'

    def ready(self):
        import apps.access_control.signals  # noqa: F401
