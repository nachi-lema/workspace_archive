from django.urls import path
from . import views

app_name = "workspaces"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("tous/", views.workspace_list, name="list"),
]