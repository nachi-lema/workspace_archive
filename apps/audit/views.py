from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import AuditLog


@login_required
def log_list(request):
    if not request.user.est_administrateur():
        return redirect("workspaces:dashboard")
    logs = AuditLog.objects.select_related("user")[:500]
    return render(request, "audit/log_list.html", {"logs": logs})