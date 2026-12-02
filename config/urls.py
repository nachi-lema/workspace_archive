from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [

    # Redirection automatique vers la connexion
    path("", RedirectView.as_view(
        pattern_name="accounts:login",
        permanent=False
    ), name="home"),

    path("admin/", admin.site.urls),

    path("accounts/", include(
        "apps.accounts.urls",
        namespace="accounts"
    )),

    path("workspaces/", include("apps.workspaces.urls")),
    path("explorer/", include("apps.folders.urls")),
    path("files/", include("apps.files_manager.urls")),
    path("corbeille/", include("apps.recycle_bin.urls")),
    path("audit/", include("apps.audit.urls")),
    path("notifications/", include("apps.notifications.urls")),
]

handler403 = "django.views.defaults.permission_denied"
handler404 = "django.views.defaults.page_not_found"
handler500 = "django.views.defaults.server_error"

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
