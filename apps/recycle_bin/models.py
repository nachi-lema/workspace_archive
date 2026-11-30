from django.db import models
from django.conf import settings
from apps.workspaces.models import Workspace


class RecycleItem(models.Model):
    TYPE_CHOICES = [("file", "Fichier"), ("folder", "Dossier")]

    item_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    object_id = models.PositiveIntegerField()
    name = models.CharField(max_length=255)
    original_path = models.CharField(max_length=500, blank=True)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="trash")
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    deleted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-deleted_at"]