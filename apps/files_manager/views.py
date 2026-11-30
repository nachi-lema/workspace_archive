from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import FileResponse, Http404
from django.views.decorators.http import require_POST
from .models import StoredFile
from .services import save_uploaded_file
from apps.folders.models import Folder
from apps.workspaces.models import Workspace
from apps.audit.utils import log_action
from django.db.models import Q
from django.utils.dateparse import parse_date
import io
import zipfile
from django.http import HttpResponse


@login_required
@require_POST
def upload(request, workspace_id):
    workspace = get_object_or_404(Workspace, id=workspace_id)
    if workspace.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    folder_id = request.POST.get("folder_id") or None
    folder = Folder.objects.filter(id=folder_id, workspace=workspace).first() if folder_id else None
    files = request.FILES.getlist("files")

    if not files:
        messages.error(request, "Aucun fichier sélectionné.")
    else:
        for f in files:
            try:
                stored = save_uploaded_file(f, workspace, folder, request.user)
                log_action(request.user, "UPLOAD_FILE", target=stored.original_name)
                messages.success(request, f"« {f.name} » importé.")
            except ValueError as e:
                messages.error(request, f"« {f.name} » : {e}")
            except Exception as e:
                messages.error(request, f"Erreur sur « {f.name} » : {e}")

    return redirect("folders:browse_folder", workspace_id=workspace_id,
                    folder_id=folder.id if folder else 0)


@login_required
def download(request, file_id):
    stored = get_object_or_404(StoredFile, id=file_id)
    if stored.workspace.owner_id != request.user.id and not request.user.est_administrateur():
        raise Http404
    log_action(request.user, "DOWNLOAD_FILE", target=stored.original_name)
    return FileResponse(
        stored.file.open("rb"),
        as_attachment=True,
        filename=stored.original_name,
        content_type=stored.mime_type or "application/octet-stream",
    )


@login_required
@require_POST
def rename(request, file_id):
    stored = get_object_or_404(StoredFile, id=file_id)
    if stored.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")
    new_name = request.POST.get("name", "").strip()
    if new_name:
        old = stored.original_name
        stored.original_name = new_name
        stored.save(update_fields=["original_name"])
        log_action(request.user, "RENAME_FILE", target=f"{old} -> {new_name}")
        messages.success(request, "Fichier renommé.")
    return redirect("folders:browse_folder", workspace_id=stored.workspace_id,
                    folder_id=stored.folder_id or 0)


@login_required
@require_POST
def delete_file(request, file_id):
    stored = get_object_or_404(StoredFile, id=file_id)
    if stored.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    from apps.recycle_bin.models import RecycleItem
    RecycleItem.objects.create(
        item_type="file",
        object_id=stored.id,
        name=stored.original_name,
        original_path=stored.folder.path if stored.folder else "/",
        workspace=stored.workspace,
        deleted_by=request.user,
    )
    stored.is_deleted = True
    stored.save()
    log_action(request.user, "DELETE_FILE", target=stored.original_name)
    messages.success(request, "Fichier déplacé dans la corbeille.")
    return redirect("folders:browse_folder", workspace_id=stored.workspace_id,
                    folder_id=stored.folder_id or 0)


@login_required
def preview(request, file_id):
    stored = get_object_or_404(StoredFile, id=file_id)
    if stored.workspace.owner_id != request.user.id and not request.user.est_administrateur():
        raise Http404
    return FileResponse(stored.file.open("rb"), content_type=stored.mime_type)


@login_required
def search(request):
    q = request.GET.get("q", "").strip()
    ext = request.GET.get("ext", "").strip()
    date_from = parse_date(request.GET.get("from", "") or "")
    date_to = parse_date(request.GET.get("to", "") or "")

    from apps.sharing.permissions import shared_with_user_files
    own = StoredFile.objects.filter(owner=request.user, is_deleted=False)
    shared = shared_with_user_files(request.user)
    qs = (own | shared).distinct()

    if q:
        qs = qs.filter(Q(original_name__icontains=q) | Q(sha256__startswith=q))
    if ext:
        qs = qs.filter(extension__iexact=ext.lstrip("."))
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)

    return render(request, "files_manager/search.html", {"results": qs[:200], "q": q})







def _collect_files(folder):
    files = list(StoredFile.objects.filter(folder=folder, is_deleted=False))
    for sub in Folder.objects.filter(parent=folder, is_deleted=False):
        files.extend(_collect_files(sub))
    return files


@login_required
def download_folder_zip(request, folder_id):
    folder = get_object_or_404(Folder, id=folder_id)
    if folder.owner_id != request.user.id and not request.user.est_administrateur():
        raise Http404

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in _collect_files(folder):
            try:
                rel = f.file.name.split("/files/", 1)[-1]
                zf.writestr(rel, f.file.read())
            except Exception:
                continue
    buffer.seek(0)
    log_action(request.user, "DOWNLOAD_FOLDER_ZIP", target=folder.path)
    return HttpResponse(
        buffer.getvalue(),
        content_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{folder.name}.zip"'},
    )