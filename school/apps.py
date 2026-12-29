import os
from django.apps import AppConfig
from django.contrib.auth import get_user_model
from django.db.models.signals import post_migrate

def create_initial_admin(sender, **kwargs):
    username = os.environ.get("RIZQEN_ADMIN_USERNAME", "").strip()
    password = os.environ.get("RIZQEN_ADMIN_PASSWORD", "")
    if not username or not password:
        return
    User = get_user_model()
    user, created = User.objects.get_or_create(
        username=username,
        defaults={"is_staff": True, "is_superuser": True, "is_active": True},
    )
    if created:
        user.set_password(password)
        user.save(update_fields=["password"])
    elif user.is_superuser:
        return

class SchoolConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'school'

    def ready(self):
        post_migrate.connect(create_initial_admin, sender=self, dispatch_uid="school.create_initial_admin")
