from django.db import models
from django.conf import settings
from apps.folders.models import Folder
from apps.files_manager.models import StoredFile


class PermissionLevel(models.TextChoices):
    READ = "READ", "Lecture seule"
    DOWNLOAD = "DOWNLOAD", "Lecture + téléchargement"
    EDIT = "EDIT", "Modification"
    FULL = "FULL", "Contrôle total"


class FolderPermission(models.Model):
    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name="permissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="folder_perms")
    level = models.CharField(max_length=20, choices=PermissionLevel.choices, default=PermissionLevel.READ)
    shared_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="folder_shares"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("folder", "user")]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.folder} → {self.user} ({self.get_level_display()})"


class FilePermission(models.Model):
    file = models.ForeignKey(StoredFile, on_delete=models.CASCADE, related_name="permissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="file_perms")
    level = models.CharField(max_length=20, choices=PermissionLevel.choices, default=PermissionLevel.READ)
    shared_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="file_shares"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("file", "user")]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.file} → {self.user} ({self.get_level_display()})"