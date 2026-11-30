import hashlib
import os
from django.db import models
from django.conf import settings
from apps.workspaces.models import Workspace
from apps.folders.models import Folder


def file_upload_path(instance, filename):
    return f"files/{instance.workspace_id}/{instance.folder_id or 'root'}/{filename}"


class StoredFile(models.Model):
    original_name = models.CharField(max_length=255)
    internal_name = models.CharField(max_length=255, unique=True)
    extension = models.CharField(max_length=20, blank=True)
    mime_type = models.CharField(max_length=100, blank=True)
    size = models.BigIntegerField(default=0)
    sha256 = models.CharField(max_length=64, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="files"
    )
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="files"
    )
    folder = models.ForeignKey(
        Folder, on_delete=models.CASCADE, null=True, blank=True, related_name="files"
    )
    file = models.FileField(upload_to=file_upload_path)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def compute_sha256(self):
        h = hashlib.sha256()
        for chunk in self.file.chunks():
            h.update(chunk)
        return h.hexdigest()

    def __str__(self):
        return self.original_name

class FileVersion(models.Model):
    parent = models.ForeignKey(StoredFile, on_delete=models.CASCADE, related_name="versions")
    version_number = models.PositiveIntegerField()
    file = models.FileField(upload_to="files/versions/")
    size = models.BigIntegerField(default=0)
    sha256 = models.CharField(max_length=64, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("parent", "version_number")]
        ordering = ["-version_number"]