"""Langue (français par défaut, anglais en option) et lecture du contenu en base, déjà traduit."""

from urllib.parse import quote

from .models import HeroSlide, Officer, Partner, Service, ServicePillar, SiteSettings, ValueItem, file_url

LANG_COOKIE = "bifanike-lang"
LANGS = ("fr", "en")


def get_lang(request):
    lang = request.COOKIES.get(LANG_COOKIE, "fr")
    return lang if lang in LANGS else "fr"


def loc(obj, field, lang):
    """Valeur traduite d'un champ « <field>_fr / <field>_en » (le français sert de secours)."""
    fr = getattr(obj, f"{field}_fr", "") or ""
    if lang == "fr":
        return fr
    return getattr(obj, f"{field}_en", "") or fr


def maps_url(address):
    return "https://www.google.com/maps/search/?api=1&query=" + quote(address or "")


def site_settings():
    return SiteSettings.load()


def hero_image(settings_obj, field):
    """Image d'en-tête d'une page, ou la photo d'équipe par défaut."""
    return file_url(getattr(settings_obj, field)) or file_url(settings_obj.team_image)


def localized_service(service, lang, number=1):
    gallery = service.gallery_urls()
    image = file_url(service.image) or (gallery[0] if gallery else "")
    return {
        "key": service.slug,
        "slug": service.slug,
        "number": f"{number:02d}",
        "title": loc(service, "title", lang),
        "summary": loc(service, "summary", lang),
        "detail": loc(service, "detail", lang),
        "points": [p.strip() for p in loc(service, "points", lang).splitlines() if p.strip()],
        "image": image,
        "gallery": gallery if len(gallery) > 1 else [],
        "photos": gallery or ([image] if image else []),
    }


def localized_pillars(lang):
    pillars = []
    services = Service.objects.filter(is_active=True).prefetch_related("photos")
    by_pillar = {}
    for s in services:
        by_pillar.setdefault(s.pillar_id, []).append(s)
    for i, pillar in enumerate(ServicePillar.objects.filter(is_active=True), start=1):
        items = [localized_service(s, lang, n) for n, s in enumerate(by_pillar.get(pillar.pk, []), start=1)]
        if not items:
            continue
        pillars.append(
            {
                "key": pillar.anchor or f"pole-{pillar.pk}",
                "number": f"{i:02d}",
                "title": loc(pillar, "title", lang),
                "summary": loc(pillar, "summary", lang),
                "image": file_url(pillar.image) or items[0]["image"],
                "services": items,
                "service_list": " · ".join(s["title"] for s in items),
                "first_slug": items[0]["slug"],
            }
        )
    return pillars


def projects(lang):
    """Une réalisation (album photo) par service affiché."""
    items = []
    for service in Service.objects.filter(is_active=True, pillar__is_active=True).select_related("pillar").prefetch_related("photos"):
        data = localized_service(service, lang)
        if not data["photos"]:
            continue
        items.append(
            {
                "key": data["slug"],
                "slug": data["slug"],
                "image": data["photos"][0],
                "photos": data["photos"],
                "count": len(data["photos"]),
                "category": data["title"],
                "title": data["summary"],
            }
        )
    return items


def slides(page, lang):
    out = []
    for i, s in enumerate(HeroSlide.objects.filter(page=page, is_active=True), start=1):
        url = file_url(s.image)
        if url:
            out.append({"image": url, "caption": loc(s, "caption", lang), "number": f"{i:02d}"})
    return out


def values(section, lang):
    return [
        {
            "icon": v.icon,
            "title": loc(v, "title", lang),
            "body": loc(v, "body", lang),
            "detail": loc(v, "detail", lang),
            "number": f"{i:02d}",
        }
        for i, v in enumerate(ValueItem.objects.filter(section=section, is_active=True), start=1)
    ]


def officers(lang):
    return [
        {"image": file_url(o.image), "role": loc(o, "role", lang), "name": o.name, "position": o.image_position}
        for o in Officer.objects.filter(is_active=True)
    ]


def partners():
    return [
        {"name": p.name, "logo": file_url(p.logo), "color": p.color, "website": p.website}
        for p in Partner.objects.filter(is_active=True)
    ]
