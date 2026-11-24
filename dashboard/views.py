"""Espace de gestion du site BIFANIKE (remplace l'administration Django)."""

from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import ProtectedError, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from website.models import ContactMessage, JobApplication, JobOffer, PageText, SiteSettings
from website.texts import DEFAULT_TEXTS

from . import permissions
from .permissions import LOCKED_MESSAGE, is_locked, slug_is_reserved_for_others
from .forms import SETTINGS_GROUPS, LoginForm, MaintenanceForm, SettingsForm, UserForm, model_form, photo_formset
from .registry import BY_SLUG, SECTIONS

User = get_user_model()


# --------------------------------------------------------------------------- accès
def staff_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('dashboard:login')}?next={request.get_full_path()}")
        if not request.user.is_staff:
            raise Http404
        return view(request, *args, **kwargs)

    return wrapper


def superuser_required(view):
    @wraps(view)
    @staff_required
    def wrapper(request, *args, **kwargs):
        if not permissions.can_manage_users(request.user):
            messages.error(request, "Seul un administrateur peut gérer les utilisateurs.")
            return redirect("dashboard:home")
        return view(request, *args, **kwargs)

    return wrapper


class LoginView(auth_views.LoginView):
    template_name = "dashboard/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse("dashboard:home")


def nav_context(request):
    """Compteurs affichés dans la barre latérale."""
    return {
        "sections": SECTIONS,
        "new_applications": JobApplication.objects.filter(status="new").count(),
        "new_messages": ContactMessage.objects.filter(handled=False).count(),
        "can_maintenance": permissions.can_control_maintenance(request.user),
        "maintenance_on": bool(getattr(request, "maintenance", None)),
    }


def page(request, template, context=None, active=""):
    ctx = nav_context(request)
    ctx.update(context or {})
    ctx["active"] = active
    return render(request, f"dashboard/{template}", ctx)


# --------------------------------------------------------------------------- tableau de bord
@staff_required
def home(request):
    from website.models import HeroSlide, Partner, Service

    open_offers = JobOffer.open_offers().count()
    stats = [
        {"label": "Offres en ligne", "value": open_offers, "url": reverse("dashboard:list", args=["offres"]), "icon": "file"},
        {"label": "Nouvelles candidatures", "value": JobApplication.objects.filter(status="new").count(),
         "url": reverse("dashboard:applications"), "icon": "users", "accent": True},
        {"label": "Messages non traités", "value": ContactMessage.objects.filter(handled=False).count(),
         "url": reverse("dashboard:messages"), "icon": "mail", "accent": True},
        {"label": "Services affichés", "value": Service.objects.filter(is_active=True).count(),
         "url": reverse("dashboard:list", args=["services"]), "icon": "briefcase"},
        {"label": "Diapositives", "value": HeroSlide.objects.filter(is_active=True).count(),
         "url": reverse("dashboard:list", args=["diaporama"]), "icon": "image"},
        {"label": "Partenaires", "value": Partner.objects.filter(is_active=True).count(),
         "url": reverse("dashboard:list", args=["partenaires"]), "icon": "handshake"},
    ]
    return page(request, "home.html", {
        "stats": stats,
        "applications": JobApplication.objects.select_related("offer")[:6],
        "messages_list": ContactMessage.objects.all()[:6],
        "offers": JobOffer.objects.all()[:5],
    }, active="home")


# --------------------------------------------------------------------------- écrans génériques
def _section(slug):
    section = BY_SLUG.get(slug)
    if not section:
        raise Http404
    return section


def _group_label(obj, section):
    field = section.model._meta.get_field(section.filter_field)
    if field.is_relation:
        return str(getattr(obj, section.filter_field))
    display = getattr(obj, f"get_{section.filter_field}_display", None)
    return display() if display else str(getattr(obj, section.filter_field))


def _cell(obj, attr):
    value = getattr(obj, attr, "")
    if callable(value):
        value = value()
    if value is True:
        return "Oui"
    if value is False:
        return "Non"
    return value if value not in (None, "") else "—"


@staff_required
def object_list(request, slug):
    section = _section(slug)
    qs = section.model.objects.all()
    if section.ordered and section.filter_field:
        # Éléments regroupés par emplacement / pôle / section, puis dans leur ordre d'affichage
        qs = qs.order_by(section.filter_field, "order", "id")
    filter_value = request.GET.get("filtre", "")
    filter_choices = []
    if section.filter_field:
        f = section.model._meta.get_field(section.filter_field)
        if f.is_relation:
            filter_choices = [(str(o.pk), str(o)) for o in f.related_model.objects.all()]
            lookup = f"{section.filter_field}_id"
        elif f.get_internal_type() == "BooleanField":
            filter_choices = [("1", "Publiées"), ("0", "Brouillons")]
            lookup = section.filter_field
        else:
            filter_choices = [(str(k), v) for k, v in f.choices]
            lookup = section.filter_field
        if filter_value:
            value = {"1": True, "0": False}.get(filter_value, filter_value) if f.get_internal_type() == "BooleanField" else filter_value
            qs = qs.filter(**{lookup: value})
    query = request.GET.get("q", "").strip()
    if query and section.search:
        cond = Q()
        for name in section.search:
            cond |= Q(**{f"{name}__icontains": query})
        qs = qs.filter(cond)
    rows = []
    group_attr = section.model._meta.get_field(section.filter_field).attname if (section.ordered and section.filter_field) else None
    for obj in qs:
        image = getattr(obj, section.image, None) if section.image else None
        group = getattr(obj, group_attr) if group_attr else None
        if rows and rows[-1]["group"] == group:
            rows[-1]["is_last"] = False
            new_group = False
        else:
            new_group = True
        rows.append({
            "group": group,
            "group_label": _group_label(obj, section) if (group_attr and new_group and not filter_value) else "",
            "is_first": new_group,
            "is_last": True,
            "obj": obj,
            "title": str(obj),
            "image": image.url if image else "",
            "cells": [_cell(obj, attr) for attr, _ in section.columns[1:]],
            "first": _cell(obj, section.columns[0][0]),
            "visible": getattr(obj, section.toggle_field, True),
            "locked": is_locked(slug, obj, request.user),
        })
    return page(request, "list.html", {
        "section": section,
        "rows": rows,
        "headers": [label for _, label in section.columns],
        "filter_choices": filter_choices,
        "filter_value": filter_value,
        "query": query,
        "can_reorder": section.ordered and not query,
        "group_field": section.filter_field if section.ordered else "",
    }, active=slug)


def _refuse_locked(request, section, obj):
    """Renvoie vers la liste avec un message si le service est réservé à d'autres comptes."""
    messages.error(request, LOCKED_MESSAGE.format(name=obj))
    return redirect("dashboard:list", slug=section.slug)


def _form_rows(form):
    """Range les champs « _fr » / « _en » côte à côte."""
    rows, pending = [], None
    for bf in form:
        if bf.name.endswith("_fr"):
            pending = bf
            continue
        if bf.name.endswith("_en") and pending is not None and pending.name[:-3] == bf.name[:-3]:
            rows.append([pending, bf])
            pending = None
            continue
        if pending is not None:
            rows.append([pending])
            pending = None
        rows.append([bf])
    if pending is not None:
        rows.append([pending])
    return rows


@staff_required
def object_form(request, slug, pk=None):
    section = _section(slug)
    obj = get_object_or_404(section.model, pk=pk) if pk else None
    if is_locked(slug, obj, request.user):
        return _refuse_locked(request, section, obj)
    FormClass = model_form(section.model, section.fields)
    formset = None
    Formset = photo_formset(section.model, section.inline["model"], section.inline["fk"]) if section.inline else None
    if request.method == "POST":
        form = FormClass(request.POST, request.FILES, instance=obj)
        if Formset:
            formset = Formset(request.POST, request.FILES, instance=obj or section.model(), prefix="photos")
        if form.is_valid() and slug == "services" and slug_is_reserved_for_others(form.cleaned_data.get("slug"), request.user):
            # Empêche de transformer un autre service (ou un nouveau) en service réservé
            form.add_error("slug", "Cette adresse est réservée à un service que vous ne pouvez pas modifier.")
        if form.is_valid() and (formset is None or formset.is_valid()):
            with transaction.atomic():
                saved = form.save()
                if formset is not None:
                    formset.instance = saved
                    formset.save()
            messages.success(request, f"« {saved} » a été enregistré.")
            if "continuer" in request.POST:
                return redirect("dashboard:edit", slug=slug, pk=saved.pk)
            return redirect("dashboard:list", slug=slug)
        messages.error(request, "Le formulaire contient des erreurs : vérifiez les champs signalés.")
    else:
        initial = {}
        if not obj and section.filter_field and request.GET.get("filtre"):
            initial[section.filter_field] = request.GET["filtre"]
        if not obj and section.ordered:
            last = section.model.objects.order_by("-order").first()
            initial["order"] = (last.order + 1) if last else 0
        form = FormClass(instance=obj, initial=initial)
        if Formset:
            formset = Formset(instance=obj or section.model(), prefix="photos")
    view_url = ""
    if obj is not None and hasattr(obj, "get_absolute_url") and getattr(obj, "is_published", False):
        view_url = obj.get_absolute_url()
    elif obj is not None and slug == "services":
        view_url = f"{reverse('services')}#{obj.slug}"
    if view_url:
        view_url = f"{settings.SITE_URL}{view_url}"  # site public (la gestion peut être sur un autre domaine)
    return page(request, "form.html", {
        "section": section,
        "obj": obj,
        "form": form,
        "rows": _form_rows(form),
        "formset": formset,
        "view_url": view_url,
    }, active=slug)


@staff_required
@require_POST
def object_delete(request, slug, pk):
    section = _section(slug)
    obj = get_object_or_404(section.model, pk=pk)
    if is_locked(slug, obj, request.user):
        return _refuse_locked(request, section, obj)
    name = str(obj)
    try:
        obj.delete()
    except ProtectedError:
        messages.error(request, f"« {name} » ne peut pas être supprimé : d'autres éléments en dépendent "
                                "(services d'un pôle, candidatures d'une offre…). Masquez-le plutôt.")
        return redirect("dashboard:edit", slug=slug, pk=pk)
    messages.success(request, f"« {name} » a été supprimé.")
    return redirect("dashboard:list", slug=slug)


@staff_required
@require_POST
def object_toggle(request, slug, pk):
    section = _section(slug)
    obj = get_object_or_404(section.model, pk=pk)
    if is_locked(slug, obj, request.user):
        return _refuse_locked(request, section, obj)
    setattr(obj, section.toggle_field, not getattr(obj, section.toggle_field))
    obj.save()
    state = getattr(obj, section.toggle_field)
    word = ("publiée" if state else "dépubliée") if section.toggle_field == "is_published" else ("affiché" if state else "masqué")
    messages.success(request, f"« {obj} » : {word}.")
    return redirect(request.POST.get("next") or reverse("dashboard:list", args=[slug]))


@staff_required
@require_POST
def object_move(request, slug, pk, direction):
    section = _section(slug)
    if not section.ordered:
        raise Http404
    obj = get_object_or_404(section.model, pk=pk)
    qs = section.model.objects.all()
    if section.filter_field:
        # L'ordre se règle à l'intérieur d'un même groupe (même diaporama, même pôle…)
        field = section.model._meta.get_field(section.filter_field)
        name = field.attname
        qs = qs.filter(**{name: getattr(obj, name)})
    items = list(qs.order_by("order", "id"))
    index = next(i for i, o in enumerate(items) if o.pk == pk)
    target = index - 1 if direction == "haut" else index + 1
    if 0 <= target < len(items):
        # Échanger sa place avec un service réservé modifierait aussi ce service
        for other in (items[index], items[target]):
            if is_locked(slug, other, request.user):
                return _refuse_locked(request, section, other)
        items[index], items[target] = items[target], items[index]
        with transaction.atomic():
            for i, o in enumerate(items):
                if o.order != i:
                    section.model.objects.filter(pk=o.pk).update(order=i)
    return redirect(request.POST.get("next") or reverse("dashboard:list", args=[slug]))


# --------------------------------------------------------------------------- réglages et textes
@staff_required
def settings_view(request):
    obj = SiteSettings.load()
    form = SettingsForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Réglages enregistrés.")
            return redirect("dashboard:settings")
        messages.error(request, "Le formulaire contient des erreurs.")
    groups = [(title, [form[name] for name in names]) for title, names in SETTINGS_GROUPS]
    return page(request, "settings.html", {"form": form, "groups": groups}, active="settings")


@staff_required
def texts_view(request):
    # Crée les textes manquants (nouvelles clés ajoutées au site)
    existing = set(PageText.objects.values_list("key", flat=True))
    missing = [
        PageText(key=k, group=g, label=label, fr=fr, en=en, order=i)
        for i, (k, g, label, fr, en) in enumerate(DEFAULT_TEXTS) if k not in existing
    ]
    if missing:
        PageText.objects.bulk_create(missing)
    groups = list(dict.fromkeys(PageText.objects.values_list("group", flat=True)))
    current = request.GET.get("page") or (groups[0] if groups else "")
    texts = list(PageText.objects.filter(group=current))
    if request.method == "POST":
        changed = 0
        for t in texts:
            fr = request.POST.get(f"fr-{t.pk}")
            en = request.POST.get(f"en-{t.pk}")
            if fr is None or en is None:
                continue
            if fr != t.fr or en != t.en:
                t.fr, t.en = fr, en
                t.save(update_fields=["fr", "en"])
                changed += 1
        messages.success(request, f"{changed} texte(s) modifié(s)." if changed else "Aucune modification.")
        return redirect(f"{reverse('dashboard:texts')}?page={current}")
    return page(request, "texts.html", {"groups": groups, "current": current, "texts": texts}, active="texts")


# --------------------------------------------------------------------------- candidatures
@staff_required
def applications(request):
    qs = JobApplication.objects.select_related("offer")
    offer_id = request.GET.get("offre", "")
    status = request.GET.get("statut", "")
    query = request.GET.get("q", "").strip()
    if offer_id:
        qs = qs.filter(offer_id=offer_id)
    if status:
        qs = qs.filter(status=status)
    if query:
        qs = qs.filter(Q(full_name__icontains=query) | Q(email__icontains=query) | Q(phone__icontains=query))
    paginator = Paginator(qs, 25)
    return page(request, "applications.html", {
        "page_obj": paginator.get_page(request.GET.get("p")),
        "offers": JobOffer.objects.all(),
        "statuses": JobApplication.STATUS_CHOICES,
        "offer_id": offer_id, "status": status, "query": query,
    }, active="applications")


@staff_required
def application_detail(request, pk):
    application = get_object_or_404(JobApplication.objects.select_related("offer"), pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(JobApplication.STATUS_CHOICES):
            application.status = new_status
            application.save(update_fields=["status"])
            messages.success(request, f"Statut mis à jour : {application.get_status_display()}.")
        return redirect("dashboard:application", pk=pk)
    return page(request, "application_detail.html", {
        "application": application, "statuses": JobApplication.STATUS_CHOICES,
    }, active="applications")


@staff_required
@require_POST
def application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    for field in ("cv", "cover_letter"):
        document = getattr(application, field)
        if document:
            document.delete(save=False)
    application.delete()
    messages.success(request, "Candidature et documents supprimés.")
    return redirect("dashboard:applications")


@staff_required
def application_document(request, pk, field):
    """Téléchargement d'un CV ou d'une lettre, réservé au personnel connecté."""
    if field not in ("cv", "cover_letter"):
        raise Http404
    application = get_object_or_404(JobApplication, pk=pk)
    document = getattr(application, field)
    if not document:
        raise Http404
    try:
        handle = document.open("rb")
    except FileNotFoundError:
        raise Http404
    label = "CV" if field == "cv" else "Lettre"
    ext = document.name.rsplit(".", 1)[-1]
    inline = request.GET.get("voir") == "1" and ext == "pdf"
    return FileResponse(handle, as_attachment=not inline, filename=f"{label} - {application.full_name}.{ext}")


# --------------------------------------------------------------------------- messages de contact
@staff_required
def messages_view(request):
    qs = ContactMessage.objects.all()
    state = request.GET.get("etat", "")
    query = request.GET.get("q", "").strip()
    if state == "nouveaux":
        qs = qs.filter(handled=False)
    elif state == "traites":
        qs = qs.filter(handled=True)
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(email__icontains=query) | Q(subject__icontains=query) | Q(company__icontains=query))
    paginator = Paginator(qs, 25)
    return page(request, "messages.html", {
        "page_obj": paginator.get_page(request.GET.get("p")), "state": state, "query": query,
    }, active="messages")


@staff_required
def message_detail(request, pk):
    message = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        message.handled = request.POST.get("handled") == "1"
        message.save(update_fields=["handled"])
        messages.success(request, "Message marqué comme traité." if message.handled else "Message remis à traiter.")
        return redirect("dashboard:message", pk=pk)
    return page(request, "message_detail.html", {"message": message}, active="messages")


@staff_required
@require_POST
def message_delete(request, pk):
    get_object_or_404(ContactMessage, pk=pk).delete()
    messages.success(request, "Message supprimé.")
    return redirect("dashboard:messages")


# --------------------------------------------------------------------------- utilisateurs
def _account_or_404(request, pk):
    """Compte visible par le compte connecté (les super administrateurs restent invisibles)."""
    account = get_object_or_404(User, pk=pk)
    if not permissions.can_see(request.user, account):
        raise Http404
    return account


@superuser_required
def users(request):
    rows = [
        {
            "account": u,
            "role": permissions.LEVEL_LABELS[permissions.level(u)] if u.is_staff or u.is_superuser else "Sans accès",
            "editable": permissions.can_edit(request.user, u),
        }
        for u in permissions.visible_users(request.user, User.objects.order_by("username")).prefetch_related("groups")
    ]
    return page(request, "users.html", {"rows": rows}, active="users")


@superuser_required
def user_form(request, pk=None):
    user = _account_or_404(request, pk) if pk else None
    if user and not permissions.can_edit(request.user, user):
        messages.error(request, f"Vous n'avez pas le droit de modifier le compte « {user.username} ».")
        return redirect("dashboard:users")
    form = UserForm(request.POST or None, instance=user, actor=request.user)
    if request.method == "POST" and form.is_valid():
        own = user and user.pk == request.user.pk
        if own and (not form.cleaned_data.get("is_superuser", True) or not form.cleaned_data["is_active"]
                    or ("is_principal" in form.fields and permissions.level(user) == permissions.PRINCIPAL
                        and not form.cleaned_data["is_principal"])):
            messages.error(request, "Vous ne pouvez pas retirer vos propres droits d'administrateur ni désactiver votre compte.")
        else:
            saved = form.save()
            if saved.pk == request.user.pk and form.cleaned_data.get("password"):
                update_session_auth_hash(request, saved)
            messages.success(request, f"Compte « {saved.username} » enregistré.")
            return redirect("dashboard:users")
    return page(request, "user_form.html", {
        "form": form, "account": user,
        "can_delete": bool(user and permissions.can_delete(request.user, user)),
    }, active="users")


@superuser_required
@require_POST
def user_delete(request, pk):
    user = _account_or_404(request, pk)
    if user.pk == request.user.pk:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
    elif not permissions.can_delete(request.user, user):
        messages.error(request, f"Vous n'avez pas le droit de supprimer le compte « {user.username} ».")
    else:
        user.delete()
        messages.success(request, "Compte supprimé.")
    return redirect("dashboard:users")


@staff_required
def maintenance_view(request):
    """Couper ou rallumer tout le site (réservé à MAINTENANCE_ADMINS, invisible pour les autres)."""
    if not permissions.can_control_maintenance(request.user):
        raise Http404
    settings_obj = SiteSettings.load()
    was_on = settings_obj.maintenance_enabled
    form = MaintenanceForm(request.POST or None, instance=settings_obj)
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        if saved.maintenance_enabled and not was_on:
            saved.maintenance_since = timezone.now()
        elif not saved.maintenance_enabled:
            saved.maintenance_since = None
        saved.save(update_fields=["maintenance_enabled", "maintenance_message_fr", "maintenance_message_en", "maintenance_since"])
        if saved.maintenance_enabled:
            messages.warning(request, "Le site est coupé : les visiteurs et les autres comptes voient la page de maintenance.")
        else:
            messages.success(request, "Le site est de nouveau en ligne.")
        return redirect("dashboard:maintenance")
    return page(request, "maintenance.html", {"form": form, "settings_obj": settings_obj}, active="maintenance")


@staff_required
def password_change(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Mot de passe modifié.")
        return redirect("dashboard:home")
    return page(request, "password.html", {"form": form}, active="password")
