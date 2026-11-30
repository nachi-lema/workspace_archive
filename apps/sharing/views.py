from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import FolderPermission, FilePermission
from .forms import ShareForm
from apps.folders.models import Folder
from apps.files_manager.models import StoredFile
from apps.notifications.models import Notification
from apps.audit.utils import log_action


@login_required
@require_POST
def share_folder(request, folder_id):
    folder = get_object_or_404(Folder, id=folder_id)
    if folder.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Vous n'êtes pas propriétaire de ce dossier.")
        return redirect("workspaces:dashboard")

    form = ShareForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Formulaire invalide.")
        return redirect("folders:browse_folder", workspace_id=folder.workspace_id, folder_id=folder.id)

    target = form.cleaned_data["username"]
    level = form.cleaned_data["level"]
    perm, created = FolderPermission.objects.update_or_create(
        folder=folder, user=target,
        defaults={"level": level, "shared_by": request.user},
    )
    Notification.objects.create(
        destinataire=target,
        type="SHARE",
        message=f"{request.user} a partagé le dossier « {folder.name} » avec vous ({perm.get_level_display()}).",
    )
    log_action(request.user, "SHARE_FOLDER", target=f"{folder.path} -> {target.username}")
    messages.success(request, f"Dossier partagé avec {target.username}.")
    return redirect("folders:browse_folder", workspace_id=folder.workspace_id, folder_id=folder.id)


@login_required
@require_POST
def share_file(request, file_id):
    stored = get_object_or_404(StoredFile, id=file_id)
    if stored.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    form = ShareForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Formulaire invalide.")
        return redirect("folders:browse_folder", workspace_id=stored.workspace_id,
                        folder_id=stored.folder_id or 0)

    target = form.cleaned_data["username"]
    level = form.cleaned_data["level"]
    perm, _ = FilePermission.objects.update_or_create(
        file=stored, user=target,
        defaults={"level": level, "shared_by": request.user},
    )
    Notification.objects.create(
        destinataire=target,
        type="SHARE",
        message=f"{request.user} a partagé le fichier « {stored.original_name} » avec vous ({perm.get_level_display()}).",
    )
    log_action(request.user, "SHARE_FILE", target=f"{stored.original_name} -> {target.username}")
    messages.success(request, f"Fichier partagé avec {target.username}.")
    return redirect("folders:browse_folder", workspace_id=stored.workspace_id,
                    folder_id=stored.folder_id or 0)


@login_required
def shared_with_me(request):
    """Vue « Partagés avec moi » : dossiers + fichiers."""
    folders = Folder.objects.filter(permissions__user=request.user, is_deleted=False).distinct()
    files = StoredFile.objects.filter(permissions__user=request.user, is_deleted=False).distinct()
    return render(request, "sharing/shared_with_me.html", {"folders": folders, "files": files})