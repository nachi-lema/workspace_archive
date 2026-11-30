from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import RecycleItem
from apps.files_manager.models import StoredFile
from apps.folders.models import Folder
from apps.audit.utils import log_action


@login_required
def trash_list(request):
    items = RecycleItem.objects.filter(
        workspace__owner=request.user
    ).select_related("workspace", "deleted_by")
    return render(request, "recycle_bin/list.html", {"items": items})


@login_required
def restore(request, item_id):
    item = get_object_or_404(RecycleItem, id=item_id)
    if item.workspace.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("recycle_bin:list")

    if item.item_type == "file":
        StoredFile.objects.filter(id=item.object_id).update(is_deleted=False)
    else:
        Folder.objects.filter(id=item.object_id).update(is_deleted=False)
    log_action(request.user, "RESTORE_ITEM", target=item.name)
    item.delete()
    messages.success(request, f"« {item.name} » restauré.")
    return redirect("recycle_bin:list")


@login_required
def purge(request, item_id):
    item = get_object_or_404(RecycleItem, id=item_id)
    if item.workspace.owner_id != request.user.id and not request.user.est_administrateur():
        messages.error(request, "Accès refusé.")
        return redirect("recycle_bin:list")

    if item.item_type == "file":
        obj = StoredFile.objects.filter(id=item.object_id).first()
        if obj:
            if obj.file and obj.file.storage.exists(obj.file.name):
                obj.file.delete(save=False)
            obj.workspace.used_bytes = max(0, obj.workspace.used_bytes - obj.size)
            obj.workspace.save(update_fields=["used_bytes"])
            obj.delete()
    else:
        Folder.objects.filter(id=item.object_id).delete()
    log_action(request.user, "PURGE_ITEM", target=item.name)
    item.delete()
    messages.success(request, "Élément supprimé définitivement.")
    return redirect("recycle_bin:list")