from celery import shared_task
from django.utils import timezone
from .models import StorageObject
from .backends import HybridStorageService
from apps.files_manager.models import StoredFile


@shared_task
def replicate_file(file_id):
    stored = StoredFile.objects.get(id=file_id)
    name, sha = HybridStorageService.replicate_to_s3(stored)
    if not name:
        return "SKIPPED (no S3)"
    StorageObject.objects.update_or_create(
        file=stored, backend="S3",
        defaults={"key": name, "status": "OK", "sha256": sha, "verified_at": timezone.now()},
    )
    return f"OK ({sha[:8]}…)"


@shared_task
def verify_all_files():
    """Vérifie périodiquement l'intégrité SHA-256 des fichiers locaux."""
    for stored in StoredFile.objects.filter(is_deleted=False):
        try:
            ok = HybridStorageService.verify_integrity(
                stored, HybridStorageService.LOCAL, stored.file.name
            )
            obj, _ = StorageObject.objects.get_or_create(
                file=stored, backend="LOCAL", defaults={"key": stored.file.name}
            )
            obj.status = "OK" if ok else "CORRUPTED"
            obj.sha256 = stored.sha256
            obj.verified_at = timezone.now()
            obj.save()
        except Exception:
            continue