from django.urls import path
from . import views

app_name = "folders"

urlpatterns = [
    path("<int:workspace_id>/", views.browse, name="browse"),
    path("<int:workspace_id>/dossier/<int:folder_id>/", views.browse, name="browse_folder"),
    path("<int:workspace_id>/dossier/nouveau/", views.create_folder, name="create_folder"),
    path("<int:workspace_id>/dossier/<int:folder_id>/supprimer/", views.delete_folder, name="delete_folder"),
]