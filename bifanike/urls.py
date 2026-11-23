from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("gestion/", include("dashboard.urls")),
    path("", include("website.urls")),
]

# En développement, Django sert lui-même les images envoyées depuis la gestion.
# En production, le serveur web doit servir MEDIA_ROOT à l'adresse MEDIA_URL.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "website.views.page_not_found"
