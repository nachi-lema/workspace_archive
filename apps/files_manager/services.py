import os
import uuid
import mimetypes
from django.utils.text import slugify
from .models import StoredFile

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
    stored.file.save(internal, uploaded_file, save=False)
    stored.save()
    stored.sha256 = stored.compute_sha256()
    stored.save(update_fields=["sha256"])

    # Mise à jour du quota
    workspace.used_bytes += uploaded_file.size
    workspace.save(update_fields=["used_bytes"])

    return stored