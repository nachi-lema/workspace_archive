from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Notification


@login_required
def list_notifications(request):
    notifs = Notification.objects.filter(destinataire=request.user)
    return render(request, "notifications/list.html", {"notifications": notifs})


@login_required
def mark_read(request, notif_id):
    n = get_object_or_404(Notification, id=notif_id, destinataire=request.user)
    n.is_read = True
    n.save()
    return redirect("notifications:list")


@login_required
def mark_all_read(request):
    Notification.objects.filter(destinataire=request.user, is_read=False).update(is_read=True)
    return redirect("notifications:list")