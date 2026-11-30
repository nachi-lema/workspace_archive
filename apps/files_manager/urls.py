from django.urls import path
from . import views

app_name = "files_manager"

urlpatterns = [
    path("<int:workspace_id>/upload/", views.upload, name="upload"),
    path("<int:file_id>/download/", views.download, name="download"),
    path("<int:file_id>/preview/", views.preview, name="preview"),
    path("<int:file_id>/rename/", views.rename, name="rename"),
    path("<int:file_id>/delete/", views.delete_file, name="delete"),
    path("recherche/", views.search, name="search"),
    path("dossier/<int:folder_id>/zip/", views.download_folder_zip, name="folder_zip"),
]