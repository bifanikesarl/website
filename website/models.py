import uuid
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.conf import settings

# Les CV et lettres ne sont jamais servis publiquement : ils sont rangés hors du
# dossier static et ne se téléchargent que depuis l'admin (personnel connecté).
private_storage = FileSystemStorage(location=settings.PRIVATE_MEDIA_ROOT)

DOCUMENT_EXTENSIONS = ["pdf", "doc", "docx"]
MAX_DOCUMENT_SIZE = 5 * 1024 * 1024  # 5 Mo


def validate_document_size(file):
    if file.size > MAX_DOCUMENT_SIZE:
        raise ValidationError("Le fichier dépasse 5 Mo. / The file is larger than 5 MB.")


def application_upload_to(instance, filename):
    ext = Path(filename).suffix.lower()
    return f"candidatures/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{ext}"


class ContactMessage(models.Model):
    """Demande envoyée depuis le formulaire de contact du site."""

    name = models.CharField("nom complet", max_length=150)
    company = models.CharField("entreprise", max_length=150, blank=True)
    email = models.EmailField("email")
    phone = models.CharField("téléphone", max_length=40, blank=True)
    subject = models.CharField("sujet", max_length=200)
    message = models.TextField("message")
    lang = models.CharField("langue", max_length=2, default="fr")
    created_at = models.DateTimeField("reçu le", auto_now_add=True)
    handled = models.BooleanField("traité", default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "demande de contact"
        verbose_name_plural = "demandes de contact"

    def __str__(self):
        return f"{self.name} — {self.subject}"


class JobOffer(models.Model):
    """Offre d'emploi. Seules les offres publiées (et non expirées) reçoivent des candidatures."""

    CONTRACT_CHOICES = [
        ("cdi", "CDI"),
        ("cdd", "CDD"),
        ("stage", "Stage"),
        ("prestation", "Prestation / sous-traitance"),
    ]
    CONTRACT_LABELS_EN = {
        "cdi": "Permanent",
        "cdd": "Fixed-term",
        "stage": "Internship",
        "prestation": "Contract / subcontracting",
    }

    title_fr = models.CharField("intitulé (français)", max_length=200)
    title_en = models.CharField("intitulé (anglais)", max_length=200, blank=True)
    slug = models.SlugField("adresse", max_length=220, unique=True, blank=True,
                            help_text="Laisser vide : rempli automatiquement depuis l'intitulé.")
    location = models.CharField("lieu", max_length=150, default="Lubumbashi")
    contract_type = models.CharField("type de contrat", max_length=20, choices=CONTRACT_CHOICES, default="cdd")
    summary_fr = models.CharField("résumé (français)", max_length=300)
    summary_en = models.CharField("résumé (anglais)", max_length=300, blank=True)
    description_fr = models.TextField("description et profil recherché (français)")
    description_en = models.TextField("description et profil recherché (anglais)", blank=True)
    closing_date = models.DateField("date limite de candidature", null=True, blank=True)
    is_published = models.BooleanField(
        "publiée", default=False,
        help_text="Cochez pour afficher l'offre sur le site et ouvrir les candidatures.",
    )
    published_at = models.DateTimeField("publiée le", null=True, blank=True, editable=False)
    created_at = models.DateTimeField("créée le", auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        verbose_name = "offre d'emploi"
        verbose_name_plural = "offres d'emploi"

    def __str__(self):
        return self.title_fr

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title_fr)[:200] or "offre"
            slug, n = base, 2
            while JobOffer.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        if self.is_published and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("job_detail", args=[self.slug])

    @property
    def is_open(self):
        """Publiée et date limite non dépassée : les candidatures sont acceptées."""
        if not self.is_published:
            return False
        return self.closing_date is None or self.closing_date >= timezone.localdate()

    def application_count(self):
        return self.applications.count()

    def status_label(self):
        if not self.is_published:
            return "Brouillon"
        return "En ligne" if self.is_open else "Expirée"

    @classmethod
    def open_offers(cls):
        today = timezone.localdate()
        return cls.objects.filter(is_published=True).filter(
            models.Q(closing_date__isnull=True) | models.Q(closing_date__gte=today)
        )

    def localized(self, lang):
        fr = lang == "fr"
        return {
            "slug": self.slug,
            "url": self.get_absolute_url(),
            "title": self.title_fr if fr or not self.title_en else self.title_en,
            "summary": self.summary_fr if fr or not self.summary_en else self.summary_en,
            "description": self.description_fr if fr or not self.description_en else self.description_en,
            "location": self.location,
            "contract": self.get_contract_type_display() if fr else self.CONTRACT_LABELS_EN[self.contract_type],
            "closing_date": self.closing_date,
            "published_at": self.published_at,
            "is_open": self.is_open,
        }


class JobApplication(models.Model):
    """Candidature à une offre publiée : CV et lettre de motivation obligatoires."""

    STATUS_CHOICES = [
        ("new", "Nouvelle"),
        ("review", "En cours d'examen"),
        ("shortlisted", "Retenue"),
        ("rejected", "Non retenue"),
    ]

    offer = models.ForeignKey(JobOffer, verbose_name="offre", on_delete=models.PROTECT, related_name="applications")
    full_name = models.CharField("nom complet", max_length=150)
    email = models.EmailField("email")
    phone = models.CharField("téléphone", max_length=40)
    message = models.TextField("message", blank=True)
    cv = models.FileField(
        "CV", upload_to=application_upload_to, storage=private_storage,
        validators=[FileExtensionValidator(DOCUMENT_EXTENSIONS), validate_document_size],
    )
    cover_letter = models.FileField(
        "lettre de motivation", upload_to=application_upload_to, storage=private_storage,
        validators=[FileExtensionValidator(DOCUMENT_EXTENSIONS), validate_document_size],
    )
    lang = models.CharField("langue", max_length=2, default="fr")
    status = models.CharField("statut", max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField("reçue le", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "candidature"
        verbose_name_plural = "candidatures"

    def __str__(self):
        return f"{self.full_name} — {self.offer}"


# ---------------------------------------------------------------------------
# Contenu du site, modifiable depuis l'espace de gestion (/gestion/)
# ---------------------------------------------------------------------------

IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif", "svg"]
MAX_IMAGE_SIZE = 8 * 1024 * 1024  # 8 Mo


def validate_image_size(file):
    if file.size > MAX_IMAGE_SIZE:
        raise ValidationError("L'image dépasse 8 Mo.")


def image_field(verbose, upload_to="site", **kwargs):
    return models.FileField(
        verbose, upload_to=upload_to, blank=True,
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS), validate_image_size], **kwargs,
    )


def file_url(field):
    try:
        return field.url if field else ""
    except ValueError:
        return ""


class Ordered(models.Model):
    order = models.PositiveIntegerField("ordre", default=0, help_text="Les plus petits nombres s'affichent en premier.")
    is_active = models.BooleanField("affiché", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class SiteSettings(models.Model):
    """Réglages généraux (une seule ligne) : coordonnées, logo, images des en-têtes."""

    company_name = models.CharField("nom de l'entreprise", max_length=120, default="BIFANIKE SARL")
    rccm = models.CharField("RCCM", max_length=60, blank=True)
    address = models.CharField("adresse complète", max_length=300, blank=True)
    street_address = models.CharField("rue (fiche Google)", max_length=200, blank=True)
    locality = models.CharField("ville", max_length=100, blank=True)
    region = models.CharField("province", max_length=100, blank=True)
    country = models.CharField("code pays", max_length=2, default="CD")
    phone1_display = models.CharField("téléphone 1 (affiché)", max_length=40, blank=True)
    phone1_value = models.CharField("téléphone 1 (format international, sans espaces)", max_length=40, blank=True)
    phone2_display = models.CharField("téléphone 2 (affiché)", max_length=40, blank=True)
    phone2_value = models.CharField("téléphone 2 (format international, sans espaces)", max_length=40, blank=True)
    email = models.EmailField("email public", blank=True)
    notification_email = models.EmailField(
        "email qui reçoit les demandes et candidatures", blank=True,
        help_text="Laisser vide pour utiliser l'email public.",
    )
    site_description = models.TextField("description du site (moteurs de recherche)", blank=True)
    logo = image_field("logo")
    founder_image = image_field("photo du fondateur")
    team_image = image_field("photo par défaut (en-têtes de page sans image propre)")
    about_hero = image_field("en-tête « À propos »")
    services_hero = image_field("en-tête « Services » (image fixe)")
    projects_hero = image_field("en-tête « Réalisations »")
    partners_hero = image_field("en-tête « Partenaires »")
    jobs_hero = image_field("en-tête « Offres d'emploi »")
    contact_hero = image_field("en-tête « Contact »")
    privacy_hero = image_field("en-tête « Confidentialité »")
    # Mode maintenance : réservé aux comptes de MAINTENANCE_ADMINS (dashboard/permissions.py),
    # volontairement absent des « Réglages » accessibles aux autres administrateurs.
    maintenance_enabled = models.BooleanField("site en maintenance", default=False)
    maintenance_message_fr = models.TextField(
        "message de maintenance (français)",
        default="Notre site est momentanément indisponible. Nous revenons très bientôt. Merci de votre patience.",
    )
    maintenance_message_en = models.TextField(
        "message de maintenance (anglais)",
        default="Our website is temporarily unavailable. We will be back very soon. Thank you for your patience.",
    )
    maintenance_since = models.DateTimeField("en maintenance depuis", null=True, blank=True)

    class Meta:
        verbose_name = "réglages du site"
        verbose_name_plural = "réglages du site"

    def __str__(self):
        return "Réglages du site"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def phones(self):
        out = []
        for display, value in ((self.phone1_display, self.phone1_value), (self.phone2_display, self.phone2_value)):
            if display:
                out.append({"display": display, "value": value or display.replace(" ", "")})
        return out

    @property
    def recipient(self):
        return self.notification_email or self.email


class PageText(models.Model):
    """Texte du site identifié par une clé (titres, paragraphes, boutons), en français et en anglais."""

    key = models.SlugField("clé", max_length=80, unique=True)
    group = models.CharField("page / section", max_length=80)
    label = models.CharField("description", max_length=160)
    fr = models.TextField("français", blank=True)
    en = models.TextField("anglais", blank=True)
    order = models.PositiveIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "texte"
        verbose_name_plural = "textes"

    def __str__(self):
        return self.label

    @property
    def multiline(self):
        return len(self.fr) > 90 or "\n" in self.fr


class HeroSlide(Ordered):
    PAGE_CHOICES = [("home", "Diaporama de l'accueil"), ("services", "En-tête de la page Services")]

    page = models.CharField("emplacement", max_length=20, choices=PAGE_CHOICES, default="home")
    image = image_field("image", upload_to="slides")
    caption_fr = models.CharField("légende (français)", max_length=150, blank=True)
    caption_en = models.CharField("légende (anglais)", max_length=150, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "diapositive"
        verbose_name_plural = "diapositives"

    def __str__(self):
        return self.caption_fr or f"Diapositive {self.pk}"


class ServicePillar(Ordered):
    title_fr = models.CharField("titre (français)", max_length=120)
    title_en = models.CharField("titre (anglais)", max_length=120, blank=True)
    summary_fr = models.TextField("résumé (français)")
    summary_en = models.TextField("résumé (anglais)", blank=True)
    image = image_field("image de la carte", upload_to="poles")
    anchor = models.SlugField("ancre", max_length=80, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "pôle d'activité"
        verbose_name_plural = "pôles d'activité"

    def __str__(self):
        return self.title_fr

    def service_count(self):
        return self.services.count()


class Service(Ordered):
    pillar = models.ForeignKey(ServicePillar, verbose_name="pôle", on_delete=models.PROTECT, related_name="services")
    slug = models.SlugField("adresse", max_length=80, unique=True, help_text="Utilisé dans /services#… et /realisations/…")
    title_fr = models.CharField("nom (français)", max_length=120)
    title_en = models.CharField("nom (anglais)", max_length=120, blank=True)
    summary_fr = models.CharField("accroche (français)", max_length=250)
    summary_en = models.CharField("accroche (anglais)", max_length=250, blank=True)
    detail_fr = models.TextField("description (français)")
    detail_en = models.TextField("description (anglais)", blank=True)
    points_fr = models.TextField("points clés (français, un par ligne)", blank=True)
    points_en = models.TextField("points clés (anglais, un par ligne)", blank=True)
    image = image_field("image principale", upload_to="services")

    class Meta(Ordered.Meta):
        verbose_name = "service"
        verbose_name_plural = "services"

    def __str__(self):
        return self.title_fr

    def photo_count(self):
        return self.photos.count()

    def gallery_urls(self):
        return [file_url(p.image) for p in self.photos.filter(is_active=True) if p.image]


class ServicePhoto(Ordered):
    service = models.ForeignKey(Service, verbose_name="service", on_delete=models.CASCADE, related_name="photos")
    image = image_field("photo", upload_to="services/galerie")

    class Meta(Ordered.Meta):
        verbose_name = "photo de service"
        verbose_name_plural = "photos de service"


class Officer(Ordered):
    name = models.CharField("nom (facultatif)", max_length=120, blank=True)
    role_fr = models.CharField("rôle (français)", max_length=120)
    role_en = models.CharField("rôle (anglais)", max_length=120, blank=True)
    image = image_field("photo", upload_to="equipe")
    image_position = models.CharField(
        "cadrage", max_length=40, default="center 25%",
        help_text="Position verticale du visage, ex. « center 25% » (0% = haut, 100% = bas).",
    )

    class Meta(Ordered.Meta):
        verbose_name = "officier"
        verbose_name_plural = "officiers"

    def __str__(self):
        return self.role_fr


class Partner(Ordered):
    name = models.CharField("nom", max_length=150)
    logo = image_field("logo", upload_to="partenaires")
    website = models.URLField("site web (facultatif)", blank=True)
    color = models.CharField("couleur d'accent", max_length=9, default="#2465a8")

    class Meta(Ordered.Meta):
        verbose_name = "partenaire"
        verbose_name_plural = "partenaires"

    def __str__(self):
        return self.name


class ValueItem(Ordered):
    SECTION_CHOICES = [
        ("why", "Accueil — Pourquoi nous choisir"),
        ("commitment", "Accueil — Nos engagements (cartes)"),
        ("about", "À propos — Nos engagements"),
    ]
    ICON_CHOICES = [
        ("method", "Liste validée (méthode)"), ("integrated", "Puzzle (offre intégrée)"),
        ("safety", "Casque de chantier"), ("client", "Service client"),
        ("safety-worker", "Agent avec casque"), ("skills", "Compétences"),
        ("trust", "Poignée de main de confiance"), ("building", "Immeuble"),
        ("growth", "Courbe de croissance"), ("network", "Réseau de partenaires"),
        ("solidarity", "Mains et cœur (solidarité)"),
        ("briefcase", "Mallette"), ("layers", "Couches"), ("shield", "Bouclier"), ("users", "Personnes"),
        ("handshake", "Poignée de main"), ("home", "Maison"), ("target", "Cible"), ("share", "Partage"),
        ("check", "Coche"), ("search", "Loupe"), ("image", "Image"),
    ]

    section = models.CharField("section", max_length=20, choices=SECTION_CHOICES)
    icon = models.CharField("icône", max_length=20, choices=ICON_CHOICES, default="check")
    title_fr = models.CharField("titre (français)", max_length=150)
    title_en = models.CharField("titre (anglais)", max_length=150, blank=True)
    body_fr = models.TextField("texte (français)")
    body_en = models.TextField("texte (anglais)", blank=True)
    detail_fr = models.CharField("mention (français, cartes d'engagement)", max_length=120, blank=True)
    detail_en = models.CharField("mention (anglais, cartes d'engagement)", max_length=120, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "point fort"
        verbose_name_plural = "points forts"

    def __str__(self):
        return self.title_fr


class LegalSection(Ordered):
    title_fr = models.CharField("titre (français)", max_length=150)
    title_en = models.CharField("titre (anglais)", max_length=150, blank=True)
    body_fr = models.TextField("texte (français)")
    body_en = models.TextField("texte (anglais)", blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "section de confidentialité"
        verbose_name_plural = "sections de confidentialité"

    def __str__(self):
        return self.title_fr
