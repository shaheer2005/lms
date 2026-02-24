from django.apps import AppConfig


class AttendanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.attendance'

    def ready(self):
        # import signals to ensure email notifications are sent
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass
