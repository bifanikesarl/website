"""Mode maintenance : quand il est activé (gestion → Maintenance, réservé à bfn3774),
toutes les pages affichent un message unique avec le code HTTP 503.
Une adresse de la gestion demandée sans être connecté renvoie vers la page de connexion.
Restent accessibles : fichiers statiques et médias (pour la page elle-même), la connexion et
la déconnexion de la gestion, et tout le site pour les comptes de MAINTENANCE_ADMINS."""

from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.db import DatabaseError
from django.http import Http404, HttpResponse, HttpResponseNotFound, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse

from dashboard.permissions import can_control_maintenance

from .models import SiteSettings


class MaintenanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        state = self._state()
        request.maintenance = state
        if state and not self._allowed(request):
            user = getattr(request, "user", None)
            if request.path.startswith(reverse("dashboard:home")) and not (user and user.is_authenticated):
                # Gestion demandée sans être connecté : on propose la connexion
                # (seul un compte autorisé à la maintenance pourra ensuite entrer).
                return redirect_to_login(request.get_full_path(), reverse("dashboard:login"))
            response = render(request, "maintenance.html", {"site": state}, status=503)
            response["Retry-After"] = "3600"
            response["Cache-Control"] = "no-store"
            return response
        return self.get_response(request)

    @staticmethod
    def _state():
        try:
            s = SiteSettings.objects.filter(pk=1).first()
        except DatabaseError:  # base pas encore migrée : le site reste ouvert
            return None
        return s if s and s.maintenance_enabled else None

    @staticmethod
    def _allowed(request):
        path = request.path
        open_prefixes = [settings.STATIC_URL, settings.MEDIA_URL,
                         reverse("dashboard:login"), reverse("dashboard:logout")]
        if any(p and path.startswith(p if p.startswith("/") else "/" + p) for p in open_prefixes):
            return True
        return can_control_maintenance(getattr(request, "user", None))


def _url_prefix(url):
    return url if url.startswith("/") else "/" + url


class AdminHostMiddleware:
    """Sépare le site public de l'espace de gestion quand settings.ADMIN_HOST est défini :
    - sur le site public, /gestion/ n'existe pas (page 404 normale) ;
    - sur le sous-domaine de gestion, seules la gestion, les fichiers statiques et les images
      répondent ; tout est marqué « noindex » et robots.txt interdit l'exploration."""

    PREFIX = "/gestion/"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        admin_host = settings.ADMIN_HOST
        if not admin_host:
            return self.get_response(request)
        host = request.get_host().rsplit(":", 1)[0].lower()
        path = request.path
        if host != admin_host:
            if path.startswith(self.PREFIX) or path == self.PREFIX.rstrip("/"):
                raise Http404  # même page 404 que pour une adresse inconnue
            return self.get_response(request)

        if path == "/robots.txt":
            response = HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain; charset=utf-8")
        elif path in ("/", self.PREFIX.rstrip("/")):
            response = HttpResponseRedirect(self.PREFIX)
        elif path.startswith((self.PREFIX, _url_prefix(settings.STATIC_URL), _url_prefix(settings.MEDIA_URL))):
            response = self.get_response(request)
        else:
            response = HttpResponseNotFound("Not Found", content_type="text/plain; charset=utf-8")
        response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        return response
