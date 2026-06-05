from django.apps import AppConfig


class MonitoreoConfig(AppConfig):
    default_auto_field = 'django.db.models.AutoField'
    name = 'monitoreo'

    def ready(self):
        from . import signals  # noqa: F401  (registra los signals)
