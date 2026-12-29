import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

class Command(BaseCommand):
    help = "Create the initial platform administrator from environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("RIZQEN_ADMIN_USERNAME", "").strip()
        password = os.environ.get("RIZQEN_ADMIN_PASSWORD", "")
        if not username or not password:
            raise CommandError("Set RIZQEN_ADMIN_USERNAME and RIZQEN_ADMIN_PASSWORD before bootstrapping.")
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"is_staff": True, "is_superuser": True, "is_active": True},
        )
        if created:
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write(self.style.SUCCESS("Initial administrator created."))
        elif not user.is_superuser:
            raise CommandError("The configured username already exists but is not a superuser; refusing to change its privileges.")
        else:
            self.stdout.write(self.style.WARNING("Initial administrator already exists; password was not changed."))
