from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import User
from .forms import AgentCreateForm
from apps.audit.utils import log_action
# apps/accounts/views.py
from django.shortcuts import render


@login_required
def profil(request):
    return render(request, "accounts/profil.html", {"user_obj": request.user})


@login_required
def agent_list(request):
    if not request.user.est_administrateur():
        return redirect("workspaces:dashboard")
    agents = User.objects.order_by("last_name")
    return render(request, "accounts/agent_list.html", {"agents": agents})


@login_required
def agent_create(request):
    if not request.user.est_administrateur():
        return redirect("workspaces:dashboard")
    form = AgentCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        agent = form.save()
        log_action(request.user, "CREATE_USER", target=agent.username)
        messages.success(request, f"Agent {agent.username} créé.")
        return redirect("accounts:agent_list")
    return render(request, "accounts/agent_form.html", {"form": form})


@login_required
def agent_toggle(request, pk):
    if not request.user.est_administrateur():
        return redirect("workspaces:dashboard")
    agent = get_object_or_404(User, pk=pk)
    agent.is_disabled = not agent.is_disabled
    agent.is_active = not agent.is_disabled
    agent.save()
    log_action(request.user, "TOGGLE_USER", target=agent.username)
    messages.info(request, f"Compte {agent.username} {'désactivé' if agent.is_disabled else 'activé'}.")
    return redirect("accounts:agent_list")


def error_403(request, exception):
    return render(request, "errors/403.html", status=403)

def error_404(request, exception):
    return render(request, "errors/404.html", status=404)

def error_500(request):
    return render(request, "errors/500.html", status=500)