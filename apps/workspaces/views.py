from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Workspace


@login_required
def dashboard(request):
    """Redirige vers l'explorateur du workspace personnel."""
    ws, _ = Workspace.objects.get_or_create(
        owner=request.user,
        defaults={"nom": f"Espace de {request.user.username}", "quota_bytes": request.user.quota_bytes},
    )
    return redirect("folders:browse", workspace_id=ws.id)


@login_required
def workspace_list(request):
    """Vue administrateur : tous les workspaces."""
    if not request.user.est_administrateur():
        return redirect("workspaces:dashboard")
    workspaces = Workspace.objects.select_related("owner").all()
    return render(request, "workspaces/list.html", {"workspaces": workspaces})