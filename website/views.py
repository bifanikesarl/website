import logging

from django.conf import settings
from django.utils.html import escape
from django.contrib import messages
from django.contrib.staticfiles import finders
from django.core.mail import send_mail
from django.http import FileResponse, Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET

from . import i18n
from .forms import ContactForm, JobApplicationForm
from .i18n import LANG_COOKIE, LANGS, get_lang, loc
from .models import JobOffer, LegalSection, Service, file_url
from .texts import load_texts

logger = logging.getLogger(__name__)

PAGE_TITLES = {
    "about": {"fr": "À propos", "en": "About"},
    "services": {"fr": "Services", "en": "Services"},
    "partners": {"fr": "Partenaires", "en": "Partners"},
    "projects": {"fr": "Réalisations", "en": "Projects"},
    "contact": {"fr": "Contact", "en": "Contact"},
    "privacy": {"fr": "Confidentialité", "en": "Privacy"},
    "jobs": {"fr": "Offres d’emploi", "en": "Careers"},
}


def _title(page, lang, s=None):
    name = (s or i18n.site_settings()).company_name
    return f"{PAGE_TITLES[page][lang]} · {name}"


def _hero(prefix, lang, image="", photos=None, position="", title=None, body=None, kicker=None):
    """Bandeau d'en-tête d'une page : textes « <prefix>_hero_* » modifiables dans la gestion."""
    txt = load_texts(lang)
    return {
        "kicker": kicker if kicker is not None else txt[f"{prefix}_hero_kicker"],
        "title": title if title is not None else txt[f"{prefix}_hero_title"],
        "body": body if body is not None else txt[f"{prefix}_hero_body"],
        "image": image,
        "photos": photos if photos and len(photos) > 1 else [],
        "position": position,
    }


def home(request):
    lang = get_lang(request)
    s = i18n.site_settings()
    return render(
        request,
        "pages/home.html",
        {
            "slides": i18n.slides("home", lang),
            "pillars": i18n.localized_pillars(lang),
            "values": i18n.values("why", lang),
            "projects": i18n.projects(lang)[:3],
            "commitments": i18n.values("commitment", lang),
            "team_image": file_url(s.team_image),
            "form": ContactForm(),
        },
    )


def about(request):
    lang = get_lang(request)
    s = i18n.site_settings()
    return render(
        request,
        "pages/about.html",
        {
            "page_title": _title("about", lang, s),
            "hero": _hero("about", lang, image=i18n.hero_image(s, "about_hero")),
            "founder_image": file_url(s.founder_image),
            "officers": i18n.officers(lang),
            "about_values": i18n.values("about", lang),
            "pillars": i18n.localized_pillars(lang),
        },
    )


def services(request):
    """Services : tous les pôles, ou un seul service (?service=<slug>), comme sur Réalisations."""
    lang = get_lang(request)
    s = i18n.site_settings()
    pillars = i18n.localized_pillars(lang)
    # Un bouton par service, dans l'ordre de la page
    service_buttons = [{"slug": sv["slug"], "title": sv["title"]} for p in pillars for sv in p["services"]]
    wanted = request.GET.get("service", "")
    selected = None
    for p in pillars:
        match = next((sv for sv in p["services"] if sv["slug"] == wanted), None)
        if match:
            # Seul ce service (et le titre de son pôle) s'affiche ; inconnu ou masqué : page complète
            selected = match
            pillars = [{**p, "services": [match]}]
            break
    photos = [sl["image"] for sl in i18n.slides("services", lang)]
    hero = _hero(
        "services", lang,
        image=file_url(s.services_hero) or (photos[0] if photos else i18n.hero_image(s, "services_hero")),
        photos=photos, position="center 62%",
    )
    return render(
        request,
        "pages/services.html",
        {
            "page_title": _title("services", lang, s),
            "hero": hero,
            "pillars": pillars,
            "service_buttons": service_buttons,
            "selected": selected,
        },
    )


def projects_page(request):
    """Réalisations : toutes les cartes, ou les photos d'un seul service (?service=<slug>)."""
    lang = get_lang(request)
    s = i18n.site_settings()
    projects = i18n.projects(lang)
    wanted = request.GET.get("service", "")
    # Service inconnu, masqué ou sans photo : on retombe sur la liste complète
    selected = next((p for p in projects if p["slug"] == wanted), None)
    return render(
        request,
        "pages/projects.html",
        {
            "page_title": _title("projects", lang, s),
            "hero": _hero("projects", lang, image=i18n.hero_image(s, "projects_hero")),
            "projects": projects,
            "selected": selected,
            "project": selected,  # utilisé par la galerie partagée avec la page album
        },
    )


def album(request, slug):
    lang = get_lang(request)
    fr = lang == "fr"
    project = next((p for p in i18n.projects(lang) if p["slug"] == slug), None)
    if project is None:
        raise Http404
    hero = _hero(
        "projects", lang,
        image=project["image"], photos=project["photos"],
        kicker="Réalisations · Album" if fr else "Projects · Album",
        title=project["category"], body=project["title"],
    )
    return render(
        request,
        "pages/album.html",
        {"page_title": _title("projects", lang), "hero": hero, "project": project},
    )


def partners_page(request):
    lang = get_lang(request)
    s = i18n.site_settings()
    return render(
        request,
        "pages/partners.html",
        {"page_title": _title("partners", lang, s), "hero": _hero("partners", lang, image=i18n.hero_image(s, "partners_hero"))},
    )


def _send(subject, body):
    recipient = i18n.site_settings().recipient or settings.CONTACT_RECIPIENT
    if not recipient:
        return
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient])
    except Exception:  # la demande reste enregistrée dans l'espace de gestion
        logger.exception("Envoi du courriel de notification impossible")


def contact(request):
    lang = get_lang(request)
    fr = lang == "fr"
    s = i18n.site_settings()
    form = ContactForm()
    if request.method == "POST":
        form = ContactForm(request.POST)
        back = request.POST.get("next") or reverse("contact")
        if not url_has_allowed_host_and_scheme(back, allowed_hosts={request.get_host()}):
            back = reverse("contact")
        if form.is_spam():
            return HttpResponseRedirect(back)
        if form.is_valid():
            message = form.save(commit=False)
            message.lang = lang
            message.save()
            _send(
                f"[Site] {message.subject}",
                "\n".join([
                    f"Nom : {message.name}",
                    f"Entreprise : {message.company or '-'}",
                    f"Email : {message.email}",
                    f"Téléphone : {message.phone or '-'}",
                    "",
                    message.message,
                ]),
            )
            messages.success(
                request,
                "Merci, votre demande a bien été envoyée. Nous vous répondrons rapidement."
                if fr
                else "Thank you, your request has been sent. We will get back to you shortly.",
            )
            return HttpResponseRedirect(f"{back}#contact")
    return render(
        request,
        "pages/contact.html",
        {"page_title": _title("contact", lang, s), "hero": _hero("contact", lang, image=i18n.hero_image(s, "contact_hero")), "form": form},
    )


def jobs(request):
    lang = get_lang(request)
    s = i18n.site_settings()
    offers = [offer.localized(lang) for offer in JobOffer.open_offers()]
    return render(
        request,
        "pages/jobs.html",
        {"page_title": _title("jobs", lang, s), "hero": _hero("jobs", lang, image=i18n.hero_image(s, "jobs_hero")), "offers": offers},
    )


def job_detail(request, slug):
    lang = get_lang(request)
    fr = lang == "fr"
    s = i18n.site_settings()
    # Seules les offres publiées existent pour le public
    offer = get_object_or_404(JobOffer, slug=slug, is_published=True)
    form = JobApplicationForm()
    if request.method == "POST":
        # Refus côté serveur si l'offre a été retirée ou a expiré entre-temps
        if not offer.is_open:
            messages.error(
                request,
                "Cette offre n’accepte plus de candidatures." if fr else "This offer is no longer accepting applications.",
            )
            return redirect(offer.get_absolute_url())
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_spam():
            return redirect(offer.get_absolute_url())
        if form.is_valid():
            application = form.save(commit=False)
            application.offer = offer
            application.lang = lang
            application.save()
            _send(
                f"[Site] Candidature : {offer.title_fr}",
                "\n".join([
                    f"Offre : {offer.title_fr}",
                    f"Nom : {application.full_name}",
                    f"Email : {application.email}",
                    f"Téléphone : {application.phone}",
                    "",
                    application.message or "(pas de message)",
                    "",
                    "Le CV et la lettre se consultent dans l'espace de gestion du site (Candidatures).",
                ]),
            )
            messages.success(
                request,
                "Merci, votre candidature a bien été envoyée. Nous vous contacterons si votre profil est retenu."
                if fr
                else "Thank you, your application has been sent. We will contact you if your profile is shortlisted.",
            )
            return HttpResponseRedirect(f"{offer.get_absolute_url()}#postuler")
    data = offer.localized(lang)
    hero = _hero("jobs", lang, image=i18n.hero_image(s, "jobs_hero"), title=data["title"], body=data["summary"])
    return render(
        request,
        "pages/job_detail.html",
        {"page_title": f"{data['title']} · {s.company_name}", "hero": hero, "offer": data, "form": form},
    )


def privacy(request):
    lang = get_lang(request)
    s = i18n.site_settings()
    sections = [
        {"number": f"{i:02d}", "title": loc(sec, "title", lang), "body": loc(sec, "body", lang)}
        for i, sec in enumerate(LegalSection.objects.filter(is_active=True), start=1)
    ]
    return render(
        request,
        "pages/privacy.html",
        {
            "page_title": _title("privacy", lang, s),
            "hero": _hero("privacy", lang, image=i18n.hero_image(s, "privacy_hero")),
            "sections": sections,
        },
    )


def set_language(request, lang):
    back = request.GET.get("next") or "/"
    if not url_has_allowed_host_and_scheme(back, allowed_hosts={request.get_host()}):
        back = "/"
    response = HttpResponseRedirect(back)
    if lang in LANGS:
        response.set_cookie(LANG_COOKIE, lang, max_age=365 * 24 * 3600, samesite="Lax")
    return response


@require_GET
def robots_txt(request):
    lines = ["User-agent: *", "Allow: /"]
    if not settings.ADMIN_HOST:  # sans sous-domaine de gestion, la gestion est sous /gestion/
        lines.append("Disallow: /gestion/")
    if settings.SITE_URL:
        lines += ["", f"Sitemap: {settings.SITE_URL}/sitemap.xml"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


@require_GET
def sitemap_xml(request):
    """Plan du site pour les moteurs de recherche : pages publiques, albums de réalisations
    et offres d'emploi ouvertes (jamais la gestion)."""
    base = settings.SITE_URL or request.build_absolute_uri("/").rstrip("/")
    # (adresse, fréquence de mise à jour, priorité, date de modification)
    entries = [(reverse("home"), "weekly", "1.0", None)]
    entries += [(reverse(n), "monthly", "0.8", None) for n in ("services", "about", "projects", "contact")]
    entries += [(reverse(n), "weekly" if n == "jobs" else "monthly", "0.6", None) for n in ("partners", "jobs")]
    entries += [(reverse("album", args=[sv.slug]), "monthly", "0.6", None)
                for sv in Service.objects.filter(is_active=True)]
    entries += [(o.get_absolute_url(), "weekly", "0.5", o.created_at.date()) for o in JobOffer.open_offers()]
    entries.append((reverse("privacy"), "yearly", "0.2", None))

    def url_xml(loc, freq, prio, lastmod):
        mod = f"<lastmod>{lastmod.isoformat()}</lastmod>" if lastmod else ""
        return (f"  <url><loc>{escape(base + loc)}</loc>{mod}"
                f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>")

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_xml(*e) for e in entries)
        + "\n</urlset>\n"
    )
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


def favicon(request):
    """Vrai fichier /favicon.ico (16, 32 et 48 px) : c'est l'adresse que Google consulte en premier
    pour l'icône affichée dans les résultats (taille multiple de 48 px exigée)."""
    path = finders.find("favicon.ico")
    if not path:
        return HttpResponseRedirect(static("favicon-48.png"))
    response = FileResponse(open(path, "rb"), content_type="image/x-icon")
    response["Cache-Control"] = "public, max-age=604800"
    return response


def page_not_found(request, exception=None):
    request.public_page = True  # page du site public, même pour une adresse /gestion/…
    return render(request, "404.html", {"page_title": "404"}, status=404)
