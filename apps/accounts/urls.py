from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import LoginForm

app_name = "accounts"

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(
        template_name="accounts/login.html",
        authentication_form=LoginForm,
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profil/", views.profil, name="profil"),
    path("agents/", views.agent_list, name="agent_list"),
    path("agents/nouveau/", views.agent_create, name="agent_create"),
    path("agents/<int:pk>/toggle/", views.agent_toggle, name="agent_toggle"),
]