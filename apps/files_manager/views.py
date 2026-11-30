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