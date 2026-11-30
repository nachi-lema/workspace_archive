from django.urls import path
from . import views

app_name = "recycle_bin"

urlpatterns = [
    path("", views.trash_list, name="list"),
    path("<int:item_id>/restaurer/", views.restore, name="restore"),
    path("<int:item_id>/purger/", views.purge, name="purge"),
]