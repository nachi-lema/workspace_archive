from django.urls import path
from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.list_notifications, name="list"),
    path("<int:notif_id>/lu/", views.mark_read, name="mark_read"),
    path("tout-lu/", views.mark_all_read, name="read_all"),
]