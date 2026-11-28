from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Folder
from apps.workspaces.models import Workspace
from apps.files_manager.models import StoredFile
from apps.audit.utils import log_action


def _build_tree(workspace, parent=None):
    """Construit l'arborescence récursivement."""
    nodes = []
    for f in Folder.objects.filter(workspace=workspace, parent=parent, is_deleted=False):
        nodes.append({
            "folder": f,
            "children": _build_tree(workspace, f),
        })
    return nodes


@login_required
def browse(request, workspace_id, folder_id=None):
    workspace = get_object_or_404(Workspace, id=workspace_id)

    # Contrôle d'accès : propriétaire ou admin
    if workspace.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    current_folder = None
    if folder_id:
        current_folder = get_object_or_404(Folder, id=folder_id, workspace=workspace)

    # Contenu du dossier courant
    subfolders = Folder.objects.filter(
        workspace=workspace, parent=current_folder, is_deleted=False
    )
    files = StoredFile.objects.filter(
        folder=current_folder, workspace=workspace, is_deleted=False
    )

    # Fil d'Ariane
    breadcrumb = []
    node = current_folder
    while node:
        breadcrumb.insert(0, node)
        node = node.parent

    context = {
        "workspace": workspace,
        "current_folder": current_folder,
        "subfolders": subfolders,
        "files": files,
        "breadcrumb": breadcrumb,
        "tree": _build_tree(workspace),
    }
    return render(request, "folders/browse.html", context)


@login_required
@require_POST
def create_folder(request, workspace_id):
    workspace = get_object_or_404(Workspace, id=workspace_id)
    if workspace.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    name = request.POST.get("name", "").strip()
    parent_id = request.POST.get("parent_id") or None
    parent = Folder.objects.filter(id=parent_id, workspace=workspace).first() if parent_id else None

    if not name:
        messages.error(request, "Le nom du dossier est requis.")
    else:
        folder, created = Folder.objects.get_or_create(
            name=name, owner=request.user, workspace=workspace, parent=parent,
        )
        if created:
            log_action(request.user, "CREATE_FOLDER", target=folder.path)
            messages.success(request, f"Dossier « {name} » créé.")
        else:
            messages.warning(request, "Ce dossier existe déjà.")

    return redirect("folders:browse_folder", workspace_id=workspace_id,
                    folder_id=parent.id if parent else 0)


@login_required
def browse_folder(request, workspace_id, folder_id):
    if folder_id == 0:
        return redirect("folders:browse", workspace_id=workspace_id)
    return browse(request, workspace_id, folder_id)


@login_required
@require_POST
def delete_folder(request, folder_id):
    folder = get_object_or_404(Folder, id=folder_id)
    if folder.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("workspaces:dashboard")

    from apps.recycle_bin.models import RecycleItem
    RecycleItem.objects.create(
        item_type="folder",
        object_id=folder.id,
        name=folder.name,
        original_path=folder.path,
        workspace=folder.workspace,
        deleted_by=request.user,
    )
    folder.is_deleted = True
    folder.save()
    log_action(request.user, "DELETE_FOLDER", target=folder.path)
    messages.success(request, "Dossier déplacé dans la corbeille.")
    return redirect("folders:browse", workspace_id=folder.workspace_id)