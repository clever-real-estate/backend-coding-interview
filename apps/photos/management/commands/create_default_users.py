from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from apps.photos.permissions import Roles

# (username, password, is_superuser, groups)
DEFAULTS: list[tuple[str, str, bool, list[str]]] = [
    ("admin", "admin", True, [Roles.EDITOR]),
    ("editor", "editor", False, [Roles.EDITOR]),
    ("reader", "reader", False, [Roles.USER]),
]


class Command(BaseCommand):
    help = "Create default users if they don't exist. Safe to run on every startup."

    def handle(self, *args, **options):
        created = []

        for username, password, is_superuser, group_names in DEFAULTS:
            if User.objects.filter(username=username).exists():
                continue

            if is_superuser:
                user = User.objects.create_superuser(username=username, password=password, email="")
            else:
                user = User.objects.create_user(username=username, password=password)

            for name in group_names:
                group, _ = Group.objects.get_or_create(name=name)
                user.groups.add(group)

            created.append((username, password))

        if not created:
            return

        width = 50
        self.stdout.write(self.style.SUCCESS("\n" + "=" * width))
        self.stdout.write(self.style.SUCCESS("  Default users created"))
        self.stdout.write(self.style.SUCCESS("  " + "-" * (width - 2)))
        for username, password in created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"  {username:<9}  password: {password:<9}  role(s): {', '.join(group_names)}"
                )
            )
        self.stdout.write(self.style.SUCCESS("=" * width + "\n"))
        self.stdout.write()
