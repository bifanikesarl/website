"""
Remplit la base avec le contenu actuel du site (textes, diaporama, pôles, services,
officiers, partenaires, points forts, confidentialité, réglages).

    python manage.py seed_site          # seulement si le contenu est vide
    python manage.py seed_site --reset  # efface le contenu éditable puis le recrée

Les offres d'emploi, candidatures et demandes de contact ne sont jamais touchées.
"""

import urllib.request
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from website import content
from website.models import (
    HeroSlide,
    LegalSection,
    Officer,
    PageText,
    Partner,
    Service,
    ServicePhoto,
    ServicePillar,
    SiteSettings,
    ValueItem,
)
from website.texts import DEFAULT_TEXTS

STATIC_DIR = Path(settings.BASE_DIR) / "static"


class Command(BaseCommand):
    help = "Importe le contenu actuel du site dans la base (pour l'espace de gestion)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Efface puis recrée le contenu éditable.")

    def handle(self, *args, **options):
        if options["reset"]:
            for model in (ServicePhoto, Service, ServicePillar, HeroSlide, Officer, Partner, ValueItem, LegalSection, PageText):
                model.objects.all().delete()
        elif Service.objects.exists() or PageText.objects.exists():
            self.stdout.write("Le contenu existe déjà : rien à faire (utilisez --reset pour tout recréer).")
            return
        self._cache = {}
        with transaction.atomic():
            self.seed_texts()
            self.seed_settings()
            self.seed_slides()
            self.seed_services()
            self.seed_people()
            self.seed_values()
            self.seed_legal()
        self.stdout.write(self.style.SUCCESS("Contenu du site importé."))

    # ------------------------------------------------------------------ images
    def load(self, path):
        """Contenu d'une image : fichier de static/ ou URL distante (None si indisponible)."""
        if not path:
            return None
        if path in self._cache:
            return self._cache[path]
        data = None
        if path.startswith("http"):
            try:
                with urllib.request.urlopen(path, timeout=15) as response:
                    data = response.read()
            except Exception as exc:  # pas de réseau : l'image restera à ajouter
                self.stderr.write(f"Image distante non récupérée ({exc}) : {path[:70]}")
        else:
            file = STATIC_DIR / path
            if file.exists():
                data = file.read_bytes()
        self._cache[path] = data
        return data

    def attach(self, field, path, name=None):
        data = self.load(path)
        if data is None:
            return
        if path.startswith("http"):
            filename = (name or "image") + ".jpg"
        else:
            filename = Path(path).name
        field.save(filename, ContentFile(data), save=False)

    # ------------------------------------------------------------------ données
    def seed_texts(self):
        for i, (key, group, label, fr, en) in enumerate(DEFAULT_TEXTS):
            PageText.objects.update_or_create(key=key, defaults=dict(group=group, label=label, fr=fr, en=en, order=i))

    def seed_settings(self):
        c = content.COMPANY
        s = SiteSettings.load()
        s.company_name = c["name"]
        s.rccm = c["rccm"]
        s.address = c["address"]
        s.street_address = c["street_address"]
        s.locality = c["locality"]
        s.region = c["region"]
        s.country = c["country"]
        s.phone1_display, s.phone1_value = c["phones"][0]["display"], c["phones"][0]["value"]
        s.phone2_display, s.phone2_value = c["phones"][1]["display"], c["phones"][1]["value"]
        s.email = c["email"]
        s.site_description = content.SITE_DESCRIPTION
        images = {
            "logo": content.LOGO,
            "founder_image": content.IMAGES["founder"],
            "team_image": content.IMAGES["hero"],
            "services_hero": content.IMAGES["servicesHero"],
            "projects_hero": content.IMAGES["project1"],
        }
        for field, path in images.items():
            if not getattr(s, field):
                self.attach(getattr(s, field), path, field)
        s.save()

    def seed_slides(self):
        for i, slide in enumerate(content.HERO_SLIDES):
            obj = HeroSlide(page="home", order=i, caption_fr=slide["fr"], caption_en=slide["en"])
            self.attach(obj.image, content.IMAGES[slide["key"]], f"slide-{slide['key']}")
            obj.save()
        for i, path in enumerate(content.SERVICES_HERO_PHOTOS):
            obj = HeroSlide(page="services", order=i)
            self.attach(obj.image, path)
            obj.save()

    def seed_services(self):
        by_key = {s["key"]: s for s in content.SERVICES}
        order = 0
        for p_index, pillar in enumerate(content.SERVICE_PILLARS):
            p = ServicePillar(
                order=p_index,
                title_fr=pillar["title"]["fr"], title_en=pillar["title"]["en"],
                summary_fr=pillar["summary"]["fr"], summary_en=pillar["summary"]["en"],
                anchor=pillar["key"],
            )
            self.attach(p.image, pillar["image"], f"pole-{pillar['key']}")
            p.save()
            for key in pillar["services"]:
                s = by_key[key]
                service = Service(
                    pillar=p, order=order, slug=content.SERVICE_SLUGS[key],
                    title_fr=s["title"]["fr"], title_en=s["title"]["en"],
                    summary_fr=s["fr"], summary_en=s["en"],
                    detail_fr=s["detail"]["fr"], detail_en=s["detail"]["en"],
                    points_fr="\n".join(s["points"]["fr"]), points_en="\n".join(s["points"]["en"]),
                )
                order += 1
                self.attach(service.image, content.IMAGES[key], f"service-{key}")
                service.save()
                for g_index, path in enumerate(content.GALLERIES.get(key, [])):
                    photo = ServicePhoto(service=service, order=g_index)
                    self.attach(photo.image, path)
                    photo.save()

    def seed_people(self):
        for i, o in enumerate(content.OFFICERS):
            officer = Officer(order=i, role_fr=o["fr"], role_en=o["en"], image_position=o["position"])
            self.attach(officer.image, o["image"])
            officer.save()
        for i, p in enumerate(content.PARTNERS):
            partner = Partner(order=i, name=p["name"], color=p["color"])
            self.attach(partner.logo, p["logo"])
            partner.save()

    def seed_values(self):
        for i, ((icon, t_fr, b_fr), (_i, t_en, b_en)) in enumerate(zip(content.HOME_VALUES["fr"], content.HOME_VALUES["en"])):
            ValueItem.objects.create(section="why", order=i, icon=icon, title_fr=t_fr, title_en=t_en, body_fr=b_fr, body_en=b_en)
        for i, (fr, en) in enumerate(zip(content.COMMITMENTS["fr"], content.COMMITMENTS["en"])):
            ValueItem.objects.create(
                section="commitment", order=i, icon=fr["icon"],
                title_fr=fr["title"], title_en=en["title"], body_fr=fr["body"], body_en=en["body"],
                detail_fr=fr["detail"], detail_en=en["detail"],
            )
        for i, v in enumerate(content.ABOUT_VALUES):
            ValueItem.objects.create(
                section="about", order=i, icon=v["icon"],
                title_fr=v["fr"][0], title_en=v["en"][0], body_fr=v["fr"][1], body_en=v["en"][1],
            )

    def seed_legal(self):
        for i, s in enumerate(content.privacy_sections()):
            LegalSection.objects.create(
                order=i, title_fr=s["title"]["fr"], title_en=s["title"]["en"],
                body_fr=s["body"]["fr"], body_en=s["body"]["en"],
            )
