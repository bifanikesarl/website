import json

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse

from .i18n import get_lang, loc, maps_url, partners, site_settings
from .models import Service, file_url
from .texts import load_texts


def _versioned_url(field):
    """Adresse d'une image envoyée depuis la gestion, suivie de « ?v=<date de modification> ».
    Quand l'image est remplacée, l'adresse change : le navigateur affiche la nouvelle
    au lieu de l'ancienne gardée en mémoire."""
    url = file_url(field)
    if not url:
        return ""
    try:
        version = int(field.storage.get_modified_time(field.name).timestamp())
    except Exception:  # fichier introuvable ou stockage sans date : adresse simple
        return url
    return f"{url}?v={version}"

NAV = [
    ("home", {"fr": "Accueil", "en": "Home"}),
    ("services", {"fr": "Services", "en": "Services"}),
    ("about", {"fr": "À propos", "en": "About"}),
    ("partners", {"fr": "Partenaires", "en": "Partners"}),
    ("projects", {"fr": "Réalisations", "en": "Projects"}),
    ("jobs", {"fr": "Offres d’emploi", "en": "Careers"}),
    ("contact", {"fr": "Contact", "en": "Contact"}),
]


def _absolute(path):
    return f"{settings.SITE_URL}{path}" if settings.SITE_URL else path


def _organization_json(s):
    data = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": s.company_name,
        "legalName": s.company_name,
        "description": s.site_description,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": s.street_address,
            "addressLocality": s.locality,
            "addressRegion": s.region,
            "addressCountry": s.country,
        },
        "telephone": [p["value"] for p in s.phones],
        "email": s.email,
        "areaServed": "République démocratique du Congo",
    }
    if s.rccm:
        data["identifier"] = {"@type": "PropertyValue", "propertyID": "RCCM", "value": s.rccm}
    if settings.SITE_URL:
        data.update(url=_absolute("/"), logo=_absolute(static("favicon-192.png")), image=_absolute(static("og-image.jpg")))
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def site(request):
    # L'espace de gestion a son propre gabarit : inutile de charger le contenu public
    if request.path.startswith("/gestion") and not getattr(request, "public_page", False):
        return {"public_site_url": f"{settings.SITE_URL}/"}
    lang = get_lang(request)
    fr = lang == "fr"
    s = site_settings()
    match = getattr(request, "resolver_match", None)
    current = match.url_name if match else None
    current = {"album": "projects", "job_detail": "jobs"}.get(current, current)

    nav = [
        {"name": name, "label": labels[lang], "url": reverse(name), "active": name == current}
        for name, labels in NAV
    ]
    footer_services = [
        {"title": loc(sv, "title", lang), "url": f"{reverse('services')}#{sv.slug}"}
        for sv in Service.objects.filter(is_active=True, pillar__is_active=True)
    ]
    company = {
        "name": s.company_name,
        "rccm": s.rccm,
        "address": s.address,
        "phones": s.phones,
        "email": s.email,
    }
    return {
        "lang": lang,
        "fr": fr,
        "txt": load_texts(lang),
        "company": company,
        "maps_url": maps_url(s.address),
        "logo": _versioned_url(s.logo) or static("img/bifanike-logo.webp"),
        "nav": nav,
        "footer_services": footer_services,
        "partners": partners(),
        "site_description": s.site_description,
        "default_title": (
            f"{s.company_name} — Sous-traitance multiservices à Lubumbashi"
            if fr
            else f"{s.company_name} — Multiservice subcontracting in Lubumbashi"
        ),
        "canonical_url": _absolute(request.path),
        "og_image": _absolute(static("og-image.jpg")),
        "organization_json": _organization_json(s),
    }
