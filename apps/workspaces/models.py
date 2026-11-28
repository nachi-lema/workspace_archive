from django.db import models
from django.conf import settings


class Workspace(models.Model):
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workspace"
    )
    nom = models.CharField(max_length=150)
    quota_bytes = models.BigIntegerField(default=0)
    used_bytes = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def quota_restant(self):
        return max(self.quota_bytes - self.used_bytes, 0)

    def quota_pct(self):
        if not self.quota_bytes:
            return 0
        return round(self.used_bytes * 100 / self.quota_bytes, 1)

    def __str__(self):
        return f"Espace de {self.owner}"