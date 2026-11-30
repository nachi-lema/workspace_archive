import os
import uuid
import mimetypes
from django.utils.text import slugify
from .models import StoredFile, FileVersion
from apps.storage.models import StorageObject
from .security import scan_file


ALLOWED_EXTENSIONS = {
    "doc", "docx", "xls", "xlsx", "csv", "pdf",
    "ppt", "pptx", "jpg", "jpeg", "png", "gif", "webp", "svg",
    "zip", "rar", "7z", "txt", "rtf", "mp3", "wav", "mp4", "avi", "mkv",
}


def save_uploaded_file(uploaded_file, workspace, folder, owner):
    ext = os.path.splitext(uploaded_file.name)[1].lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Extension « {ext} » non autorisée.")

    mime, _ = mimetypes.guess_type(uploaded_file.name)
    internal = f"{uuid.uuid4().hex}_{slugify(os.path.splitext(uploaded_file.name)[0])[:40]}.{ext}"

    stored = StoredFile(
        original_name=uploaded_file.name,
        internal_name=internal,
        extension=ext,
        mime_type=mime or "application/octet-stream",
        size=uploaded_file.size,
        owner=owner,
        workspace=workspace,
        folder=folder,
    )

    try:
        scan_file(uploaded_file)
    except ValidationError as e:
        raise ValueError(str(e.messages[0]))

    stored.file.save(internal, uploaded_file, save=False)
    stored.save()
    stored.sha256 = stored.compute_sha256()
    stored.save(update_fields=["sha256"])

    # Mise à jour du quota
    workspace.used_bytes += uploaded_file.size
    workspace.save(update_fields=["used_bytes"])

    # À la fin de save_uploaded_file() dans files_manager/services.py
    StorageObject.objects.create(
        file=stored, backend="LOCAL", key=stored.file.name,
        sha256=stored.sha256,
    )

    # Réplication asynchrone si Celery dispo, sinon synchrone
    try:
        from apps.storage.tasks import replicate_file
        replicate_file.delay(stored.id)
    except Exception:
        pass

    return stored


def create_new_version(stored_file, uploaded_file, user):
    last = stored_file.versions.first()
    number = (last.version_number if last else 0) + 1
    v = FileVersion(parent=stored_file, version_number=number, created_by=user)
    v.file.save(uploaded_file.name, uploaded_file, save=False)
    v.size = uploaded_file.size
    v.save()

    # Remplacer le fichier courant
    stored_file.file.delete(save=False)
    stored_file.file = v.file
    stored_file.size = v.size
    stored_file.sha256 = stored_file.compute_sha256()
    stored_file.save()
    return v