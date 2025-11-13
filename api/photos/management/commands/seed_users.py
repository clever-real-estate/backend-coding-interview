from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token


class Command(BaseCommand):
    help = "Seed the database with two initial users and their tokens"

    def handle(self, *args, **kwargs):
        users_data = [
            {
                "username": "ryan",
                "email": "ryan@example.com",
                "password": "adminpassword123",
                "is_staff": True,
                "is_superuser": True,
            },
            {
                "username": "toby",
                "email": "toby@example.com",
                "password": "userpassword123",
                "is_staff": False,
                "is_superuser": False,
            },
        ]

        for user_data in users_data:
            username = user_data["username"]
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(user_data["password"])
                user.email = user_data["email"]
                user.is_staff = user_data["is_staff"]
                user.is_superuser = user_data["is_superuser"]
                user.save()
                token, _ = Token.objects.get_or_create(user=user)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created user '{username}' with token: {token.key}"
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f"User '{username}' already exists")
                )
