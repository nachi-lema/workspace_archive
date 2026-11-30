from django.urls import path
from . import views

app_name = "sharing"

urlpatterns = [
    path("dossier/<int:folder_id>/partager/", views.share_folder, name="share_folder"),
    path("fichier/<int:file_id>/partager/", views.share_file, name="share_file"),
    path("recus/", views.shared_with_me, name="shared_with_me"),
]