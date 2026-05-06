from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'

    def ready(self):
        from django.apps import apps

        try:
            auth_config = apps.get_app_config('auth')
            auth_config.verbose_name = 'Authentication and Authorization (DO NOT MODIFY)'
        except LookupError:
            pass

        import apps.core.signals  # noqa
