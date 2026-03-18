from django.apps import AppConfig
from django.conf import settings


def create_default_groups():
    try:
        from django.contrib.auth.models import Group
        Group.objects.get_or_create(name='Administrator')
        Group.objects.get_or_create(name='Staff')
    except Exception:
        # Running before migrations or without DB access — ignore
        pass


class RoomkeyutilizationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'roomkeyutilization'

    def ready(self):
        # Ensure default groups exist (safe to call on every startup)
        create_default_groups()
