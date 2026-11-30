from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    telephone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Téléphone"
    )

    departement = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Département"
    )

    photo = models.ImageField(
        upload_to="users/photos/",
        blank=True,
        null=True,
        verbose_name="Photo de profil"
    )

    quota_bytes = models.BigIntegerField(
        default=5 * 1024 * 1024 * 1024,
        verbose_name="Quota de stockage (octets)",
        help_text="Quota par défaut : 5 Go"
    )

    is_disabled = models.BooleanField(
        default=False,
        verbose_name="Compte désactivé"
    )

    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name="Date de modification"
    )

    @property
    def est_administrateur(self):
        return self.is_superuser

    @property
    def est_super_admin(self):
        return self.is_superuser

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def quota_go(self):
        return round(self.quota_bytes / (1024 ** 3), 2)
