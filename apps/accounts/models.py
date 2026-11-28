from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = "SUPER_ADMIN", "Super administrateur"
        ADMIN = "ADMIN", "Administrateur"
        AGENT = "AGENT", "Agent"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.AGENT)
    telephone = models.CharField(max_length=30, blank=True)
    departement = models.CharField(max_length=150, blank=True)
    photo = models.ImageField(upload_to="users/photos/", blank=True, null=True)
    quota_bytes = models.BigIntegerField(default=5 * 1024 * 1024 * 1024)  # 5 Go par défaut
    is_disabled = models.BooleanField(default=False)
    date_modification = models.DateTimeField(auto_now=True)

    def est_administrateur(self):
        return self.is_superuser or self.role in (self.Role.ADMIN, self.Role.SUPER_ADMIN)

    def est_super_admin(self):
        return self.is_superuser or self.role == self.Role.SUPER_ADMIN

    def __str__(self):
        return self.get_full_name() or self.username