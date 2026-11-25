import shutil
import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import models
from .models import JobApplication, JobOffer

TMP_MEDIA = tempfile.mkdtemp()


def pdf(name="cv.pdf", size=1000):
    return SimpleUploadedFile(name, b"%PDF-1.4 " + b"0" * size, content_type="application/pdf")


@override_settings(PRIVATE_MEDIA_ROOT=TMP_MEDIA)
class JobOfferTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        models.private_storage.location = TMP_MEDIA
        models.private_storage.base_location = TMP_MEDIA

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def make_offer(self, **kwargs):
        data = dict(title_fr="Opérateur d'engins", summary_fr="Résumé", description_fr="Description", is_published=True)
        data.update(kwargs)
        return JobOffer.objects.create(**data)

    def apply(self, offer, **files):
        data = {
            "full_name": "Jean Test",
            "email": "jean@example.com",
            "phone": "+243000000000",
            "consent": "on",
            "cv": files.get("cv", pdf()),
            "cover_letter": files.get("cover_letter", pdf("lettre.pdf")),
        }
        return self.client.post(reverse("job_detail", args=[offer.slug]), data)

    def test_list_shows_only_open_published_offers(self):
        self.make_offer(title_fr="Publiée")
        self.make_offer(title_fr="Brouillon", is_published=False)
        self.make_offer(title_fr="Expirée", closing_date=timezone.localdate() - timedelta(days=1))
        html = self.client.get(reverse("jobs")).content.decode()
        self.assertIn("Publiée", html)
        self.assertNotIn("Brouillon", html)
        self.assertNotIn("Expirée", html)

    def test_application_to_published_offer_is_saved(self):
        offer = self.make_offer()
        response = self.apply(offer)
        self.assertEqual(response.status_code, 302)
        application = JobApplication.objects.get()
        self.assertEqual(application.offer, offer)
        self.assertTrue(application.cv.name.startswith("candidatures/"))

    def test_unpublished_offer_is_hidden_and_refuses_applications(self):
        offer = self.make_offer(is_published=False)
        self.assertEqual(self.client.get(reverse("job_detail", args=[offer.slug])).status_code, 404)
        self.assertEqual(self.apply(offer).status_code, 404)
        self.assertFalse(JobApplication.objects.exists())

    def test_expired_offer_refuses_applications(self):
        offer = self.make_offer(closing_date=timezone.localdate() - timedelta(days=1))
        self.apply(offer)
        self.assertFalse(JobApplication.objects.exists())

    def test_wrong_file_type_is_rejected(self):
        offer = self.make_offer()
        exe = SimpleUploadedFile("cv.exe", b"MZ", content_type="application/octet-stream")
        response = self.apply(offer, cv=exe)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(JobApplication.objects.exists())

    def test_too_large_file_is_rejected(self):
        offer = self.make_offer()
        self.apply(offer, cv=pdf(size=models.MAX_DOCUMENT_SIZE + 1))
        self.assertFalse(JobApplication.objects.exists())

    def test_documents_are_staff_only(self):
        offer = self.make_offer()
        self.apply(offer)
        application = JobApplication.objects.get()
        url = reverse("dashboard:application_document", args=[application.pk, "cv"])
        self.assertEqual(self.client.get(url).status_code, 302)  # renvoi vers la connexion de la gestion
        staff = get_user_model().objects.create_user("rh", password="x", is_staff=True)
        self.client.force_login(staff)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])


class ProjectsByServiceTests(TestCase):
    """Boutons « réalisations » : un service choisi affiche ses photos."""

    @classmethod
    def setUpTestData(cls):
        pillar = models.ServicePillar.objects.create(title_fr="Mines", summary_fr="Pôle mines")
        cls.welding = models.Service.objects.create(
            pillar=pillar, slug="soudure", title_fr="Soudure", summary_fr="Soudure industrielle",
            detail_fr="Détail", image="services/soudure.jpg",
        )
        cls.transport = models.Service.objects.create(
            pillar=pillar, slug="transport", title_fr="Transport", summary_fr="Transport de minerai",
            detail_fr="Détail", image="services/transport.jpg",
        )
        models.Service.objects.create(pillar=pillar, slug="sans-photo", title_fr="Sans photo", summary_fr="-", detail_fr="-")

    def test_all_services_listed_by_default(self):
        html = self.client.get(reverse("projects")).content.decode()
        self.assertIn("?service=soudure", html)
        self.assertIn("?service=transport", html)
        self.assertNotIn("?service=sans-photo", html)  # aucun bouton pour un service sans photo
        self.assertIn("project-card", html)
        self.assertNotIn("data-viewer", html)

    def test_selected_service_shows_its_photos_only(self):
        html = self.client.get(reverse("projects"), {"service": "soudure"}).content.decode()
        self.assertIn("services/soudure.jpg", html)
        self.assertNotIn("services/transport.jpg", html)
        self.assertIn("data-viewer", html)
        self.assertIn('aria-current="page">Soudure<', html)

    def test_unknown_service_falls_back_to_all(self):
        response = self.client.get(reverse("projects"), {"service": "inconnu"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("project-card", response.content.decode())

    def test_services_page_shows_one_button_per_service(self):
        html = self.client.get(reverse("services")).content.decode()
        for slug in ("soudure", "transport", "sans-photo"):
            self.assertIn(reverse("services") + f"?service={slug}#nos-services", html)
        self.assertIn('id="transport"', html)

    def test_selected_service_shows_only_that_service(self):
        html = self.client.get(reverse("services"), {"service": "soudure"}).content.decode()
        self.assertIn('id="soudure"', html)
        self.assertNotIn('id="transport"', html)

    def test_unknown_service_shows_all_services(self):
        html = self.client.get(reverse("services"), {"service": "inconnu"}).content.decode()
        self.assertIn('id="soudure"', html)
        self.assertIn('id="transport"', html)

    def test_services_page_links_to_service_projects(self):
        html = self.client.get(reverse("services")).content.decode()
        self.assertIn(reverse("projects") + "?service=soudure#realisations", html)
        # Pas de bouton « Voir les réalisations » pour un service sans photo
        # (le filtre de la page Services, /services?service=sans-photo, reste normal).
        self.assertNotIn(reverse("projects") + "?service=sans-photo", html)


ADMIN = "espace.example.com"


@override_settings(ADMIN_HOST=ADMIN, ALLOWED_HOSTS=["site.example.com", ADMIN], SITE_URL="https://site.example.com")
class AdminHostTests(TestCase):
    """La gestion ne répond que sur son sous-domaine, invisible pour les moteurs de recherche."""

    def test_gestion_is_404_on_public_site(self):
        for path in ("/gestion/", "/gestion/connexion/", "/gestion"):
            self.assertEqual(self.client.get(path, HTTP_HOST="site.example.com").status_code, 404, path)

    def test_public_site_still_works(self):
        self.assertEqual(self.client.get("/", HTTP_HOST="site.example.com").status_code, 200)

    def test_admin_host_serves_only_gestion(self):
        r = self.client.get("/gestion/connexion/", HTTP_HOST=ADMIN)
        self.assertEqual(r.status_code, 200)
        self.assertIn("noindex", r["X-Robots-Tag"])
        self.assertContains(r, 'href="https://site.example.com/"')  # « Retour au site »
        r = self.client.get("/", HTTP_HOST=ADMIN)
        self.assertEqual((r.status_code, r["Location"]), (302, "/gestion/"))
        for path in ("/services", "/sitemap.xml", "/contact"):
            self.assertEqual(self.client.get(path, HTTP_HOST=ADMIN).status_code, 404, path)

    def test_robots(self):
        public = self.client.get("/robots.txt", HTTP_HOST="site.example.com").content.decode()
        self.assertNotIn("gestion", public)
        self.assertIn("Sitemap: https://site.example.com/sitemap.xml", public)
        admin = self.client.get("/robots.txt", HTTP_HOST=ADMIN).content.decode()
        self.assertIn("Disallow: /", admin)


@override_settings(SITE_URL="https://site.example.com")
class SitemapTests(TestCase):
    def test_sitemap_lists_public_pages_only(self):
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn("<loc>https://site.example.com/</loc>", body)
        self.assertIn("<loc>https://site.example.com/services</loc>", body)
        self.assertIn("<priority>1.0</priority>", body)
        self.assertNotIn("gestion", body)


class FaviconTests(TestCase):
    """Google n'affiche l'icône que si elle est carrée et multiple de 48 px."""

    def test_favicon_ico_is_a_real_file(self):
        r = self.client.get("/favicon.ico")
        self.assertEqual((r.status_code, r["Content-Type"]), (200, "image/x-icon"))
        self.assertTrue(b"".join(r.streaming_content).startswith(b"\x00\x00\x01\x00"))  # en-tête ICO

    def test_home_declares_icons_multiple_of_48(self):
        html = self.client.get("/").content.decode()
        self.assertIn('<link rel="icon" href="/favicon.ico" sizes="48x48" />', html)
        self.assertIn('sizes="96x96"', html)
        self.assertNotIn("favicon-32.png", html)
