from django.db import models


class StorageObject(models.Model):
    BACKEND_CHOICES = [("LOCAL", "Local"), ("S3", "S3")]

    file = models.ForeignKey(
        "files_manager.StoredFile", on_delete=models.CASCADE, related_name="storage_objects"
    )
    backend = models.CharField(max_length=10, choices=BACKEND_CHOICES)
    key = models.CharField(max_length=500)
    status = models.CharField(max_length=20, default="OK")
    sha256 = models.CharField(max_length=64, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("file", "backend")]