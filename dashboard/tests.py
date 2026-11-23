import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from website.models import JobOffer, PageText, Partner, Service, ServicePillar

TMP_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class DashboardTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user("editeur", password="x", is_staff=True)
        self.admin = User.objects.create_user("admin", password="x", is_staff=True, is_superuser=True)
        self.visitor = User.objects.create_user("visiteur", password="x")

    def test_login_required(self):
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("dashboard:login"), response["Location"])

    def test_non_staff_cannot_log_in(self):
        response = self.client.post(reverse("dashboard:login"), {"username": "visiteur", "password": "x"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "pas accès")

    def test_every_screen_loads(self):
        self.client.force_login(self.admin)
        pillar = ServicePillar.objects.create(title_fr="Pôle", summary_fr="Résumé")
        Service.objects.create(pillar=pillar, slug="test", title_fr="Service", summary_fr="a", detail_fr="b")
        names = ["home", "settings", "texts", "applications", "messages", "users", "user_add", "password"]
        for name in names:
            self.assertEqual(self.client.get(reverse(f"dashboard:{name}")).status_code, 200, name)
        for slug in ["diaporama", "poles", "services", "officiers", "partenaires", "points-forts", "confidentialite", "offres"]:
            self.assertEqual(self.client.get(reverse("dashboard:list", args=[slug])).status_code, 200, slug)
            self.assertEqual(self.client.get(reverse("dashboard:add", args=[slug])).status_code, 200, slug)

    def test_create_partner_and_toggle(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse("dashboard:add", args=["partenaires"]),
                                    {"name": "Nouveau", "color": "#123456", "order": 0, "is_active": "on"})
        self.assertEqual(response.status_code, 302)
        partner = Partner.objects.get(name="Nouveau")
        self.assertIn("Nouveau", self.client.get(reverse("partners")).content.decode())
        self.client.post(reverse("dashboard:toggle", args=["partenaires", partner.pk]))
        partner.refresh_from_db()
        self.assertFalse(partner.is_active)

    def test_publish_offer_from_dashboard(self):
        self.client.force_login(self.staff)
        offer = JobOffer.objects.create(title_fr="Soudeur", summary_fr="s", description_fr="d")
        self.assertEqual(self.client.get(offer.get_absolute_url()).status_code, 404)
        self.client.post(reverse("dashboard:toggle", args=["offres", offer.pk]))
        self.assertEqual(self.client.get(offer.get_absolute_url()).status_code, 200)

    def test_edited_text_appears_on_site(self):
        self.client.force_login(self.staff)
        self.client.get(reverse("dashboard:texts"))  # crée les textes manquants
        text = PageText.objects.get(key="home_hero_title")
        self.client.post(f"{reverse('dashboard:texts')}?page={text.group}",
                         {**{f"fr-{t.pk}": t.fr for t in PageText.objects.filter(group=text.group)},
                          **{f"en-{t.pk}": t.en for t in PageText.objects.filter(group=text.group)},
                          f"fr-{text.pk}": "Titre modifié depuis la gestion"})
        self.assertContains(self.client.get(reverse("home")), "Titre modifié depuis la gestion")

    def test_only_superuser_manages_users(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("dashboard:users")).status_code, 302)


class RestrictedServiceTests(TestCase):
    """Le service « informatique » n'est modifiable que par altisphere-group et bfn3774."""

    def setUp(self):
        User = get_user_model()
        self.boss = User.objects.create_user("Christian", password="x", is_staff=True, is_superuser=True)
        self.altis = User.objects.create_user("altisphere-group", password="x", is_staff=True, is_superuser=True)
        pillar = ServicePillar.objects.create(title_fr="Services", summary_fr="Résumé")
        self.it = Service.objects.create(pillar=pillar, slug="informatique", title_fr="Informatique", summary_fr="a", detail_fr="b", order=0)
        self.food = Service.objects.create(pillar=pillar, slug="restauration", title_fr="Restauration", summary_fr="a", detail_fr="b", order=1)

    def data(self, service, **changes):
        d = {"pillar": service.pillar_id, "slug": service.slug, "title_fr": service.title_fr, "summary_fr": "a",
             "detail_fr": "b", "order": service.order, "is_active": "on",
             "photos-TOTAL_FORMS": "0", "photos-INITIAL_FORMS": "0", "photos-MIN_NUM_FORMS": "0", "photos-MAX_NUM_FORMS": "1000"}
        d.update(changes)
        return d

    def test_other_admin_cannot_open_edit_delete_toggle_or_move(self):
        self.client.force_login(self.boss)
        self.assertRedirects(self.client.get(reverse("dashboard:edit", args=["services", self.it.pk])), reverse("dashboard:list", args=["services"]))
        self.client.post(reverse("dashboard:edit", args=["services", self.it.pk]), self.data(self.it, title_fr="Piraté"))
        self.client.post(reverse("dashboard:delete", args=["services", self.it.pk]))
        self.client.post(reverse("dashboard:toggle", args=["services", self.it.pk]))
        self.client.post(reverse("dashboard:move", args=["services", self.food.pk, "haut"]))
        self.it.refresh_from_db()
        self.assertEqual(self.it.title_fr, "Informatique")
        self.assertTrue(self.it.is_active)
        self.assertEqual(self.it.order, 0)

    def test_other_admin_cannot_turn_another_service_into_the_reserved_one(self):
        self.client.force_login(self.boss)
        self.it.slug = "ancien"
        self.it.save()
        self.client.post(reverse("dashboard:edit", args=["services", self.food.pk]), self.data(self.food, slug="informatique"))
        self.food.refresh_from_db()
        self.assertEqual(self.food.slug, "restauration")

    def test_other_admin_can_still_edit_other_services(self):
        self.client.force_login(self.boss)
        self.client.post(reverse("dashboard:edit", args=["services", self.food.pk]), self.data(self.food, title_fr="Cuisine"))
        self.food.refresh_from_db()
        self.assertEqual(self.food.title_fr, "Cuisine")

    def test_authorised_account_can_edit(self):
        self.client.force_login(self.altis)
        self.assertEqual(self.client.get(reverse("dashboard:edit", args=["services", self.it.pk])).status_code, 200)
        self.client.post(reverse("dashboard:edit", args=["services", self.it.pk]), self.data(self.it, title_fr="Informatique & réseaux"))
        self.it.refresh_from_db()
        self.assertEqual(self.it.title_fr, "Informatique & réseaux")


class AccountHierarchyTests(TestCase):
    """Super administrateurs > administrateurs principaux > administrateurs > éditeurs."""

    def setUp(self):
        from django.contrib.auth.models import Group
        User = get_user_model()
        principal, _ = Group.objects.get_or_create(name="Administrateurs principaux")
        mk = lambda name, su: User.objects.create_user(name, password="x", is_staff=True, is_superuser=su)
        self.altis = mk("altisphere-group", True)
        self.boss = mk("Christian", True)
        self.boss.groups.add(principal)
        self.admin = mk("admin2", True)
        self.editor = mk("editeur", False)

    def edit(self, actor, target, **changes):
        self.client.force_login(actor)
        data = {"username": target.username, "first_name": "", "last_name": "", "email": "", "is_active": "on"}
        if target.is_superuser:
            data["is_superuser"] = "on"
        data.update(changes)
        return self.client.post(reverse("dashboard:user_edit", args=[target.pk]), data)

    def test_super_admin_is_invisible_to_others(self):
        self.client.force_login(self.boss)
        self.assertNotContains(self.client.get(reverse("dashboard:users")), "altisphere-group")
        self.assertEqual(self.client.get(reverse("dashboard:user_edit", args=[self.altis.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("dashboard:user_delete", args=[self.altis.pk])).status_code, 404)
        self.client.force_login(self.altis)
        self.assertContains(self.client.get(reverse("dashboard:users")), "altisphere-group")

    def test_super_admin_can_edit_and_delete_principal(self):
        self.edit(self.altis, self.boss, first_name="Chris")
        self.boss.refresh_from_db()
        self.assertEqual(self.boss.first_name, "Chris")
        self.client.post(reverse("dashboard:user_delete", args=[self.boss.pk]))
        self.assertFalse(get_user_model().objects.filter(pk=self.boss.pk).exists())

    def test_only_super_admin_names_a_principal(self):
        self.edit(self.boss, self.admin, is_principal="on")
        self.assertFalse(self.admin.groups.exists())
        self.edit(self.altis, self.admin, is_principal="on")
        self.assertTrue(self.admin.groups.filter(name="Administrateurs principaux").exists())

    def test_principal_manages_admins_and_editors(self):
        self.edit(self.boss, self.admin, first_name="Modifié")
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.first_name, "Modifié")
        self.client.post(reverse("dashboard:user_delete", args=[self.admin.pk]))
        self.assertFalse(get_user_model().objects.filter(pk=self.admin.pk).exists())

    def test_ordinary_admin_limits(self):
        # ne touche ni au principal ni à un autre administrateur
        self.edit(self.admin, self.boss, first_name="Piraté")
        self.client.post(reverse("dashboard:user_delete", args=[self.boss.pk]))
        self.boss.refresh_from_db()
        self.assertEqual(self.boss.first_name, "")
        # mais gère les éditeurs
        self.client.post(reverse("dashboard:user_delete", args=[self.editor.pk]))
        self.assertFalse(get_user_model().objects.filter(pk=self.editor.pk).exists())

    def test_reserved_username_cannot_be_taken(self):
        self.client.force_login(self.boss)
        self.client.post(reverse("dashboard:user_add"), {"username": "bfn3774", "password": "Mot-de-passe-solide-42", "is_active": "on"})
        self.assertFalse(get_user_model().objects.filter(username="bfn3774").exists())
        self.edit(self.boss, self.editor, username="bfn3774")
        self.editor.refresh_from_db()
        self.assertEqual(self.editor.username, "editeur")


class MaintenanceModeTests(TestCase):
    """Seul bfn3774 coupe le site ; une fois coupé, tout affiche la page de maintenance."""

    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user("bfn3774", password="x", is_staff=True, is_superuser=True)
        self.boss = User.objects.create_user("Christian", password="x", is_staff=True, is_superuser=True)

    def switch(self, on, message="Retour demain."):
        self.client.force_login(self.owner)
        data = {"maintenance_message_fr": message, "maintenance_message_en": "Back tomorrow."}
        if on:
            data["maintenance_enabled"] = "on"
        return self.client.post(reverse("dashboard:maintenance"), data)

    def test_only_owner_sees_the_switch(self):
        self.client.force_login(self.boss)
        self.assertEqual(self.client.get(reverse("dashboard:maintenance")).status_code, 404)
        self.assertNotContains(self.client.get(reverse("dashboard:home")), reverse("dashboard:maintenance"))
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(reverse("dashboard:maintenance")).status_code, 200)

    def test_site_is_closed_for_everyone_but_owner(self):
        self.switch(True)
        self.client.logout()
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "Retour demain.", status_code=503)
        self.assertEqual(self.client.get(reverse("services")).status_code, 503)
        self.assertEqual(self.client.get(reverse("dashboard:login")).status_code, 200)  # connexion possible
        # une page de la gestion sans être connecté renvoie vers la connexion
        response = self.client.get(reverse("dashboard:maintenance"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("dashboard:login")))
        self.client.force_login(self.boss)
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 503)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)

    def test_switching_back_on(self):
        self.switch(True)
        self.switch(False)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)


class OwnerAboveSuperAdminTests(TestCase):
    """bfn3774 (propriétaire) > altisphere-group (super administrateur) > Christian."""

    def setUp(self):
        from django.contrib.auth.models import Group
        User = get_user_model()
        mk = lambda name: User.objects.create_user(name, password="x", is_staff=True, is_superuser=True)
        self.owner, self.altis, self.boss = mk("bfn3774"), mk("altisphere-group"), mk("Christian")
        self.boss.groups.add(Group.objects.get_or_create(name="Administrateurs principaux")[0])

    def test_super_admin_cannot_see_or_touch_owner(self):
        self.client.force_login(self.altis)
        page = self.client.get(reverse("dashboard:users"))
        self.assertNotContains(page, "bfn3774")
        self.assertContains(page, "Christian")
        self.assertEqual(self.client.get(reverse("dashboard:user_edit", args=[self.owner.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("dashboard:user_delete", args=[self.owner.pk])).status_code, 404)
        self.assertTrue(get_user_model().objects.filter(username="bfn3774").exists())

    def test_super_admin_can_delete_principal(self):
        self.client.force_login(self.altis)
        self.client.post(reverse("dashboard:user_delete", args=[self.boss.pk]))
        self.assertFalse(get_user_model().objects.filter(username="Christian").exists())

    def test_owner_sees_and_manages_everyone(self):
        self.client.force_login(self.owner)
        page = self.client.get(reverse("dashboard:users"))
        self.assertContains(page, "altisphere-group")
        self.assertContains(page, "Christian")
        self.client.post(reverse("dashboard:user_delete", args=[self.altis.pk]))
        self.assertFalse(get_user_model().objects.filter(username="altisphere-group").exists())

    def test_principal_sees_neither_top_account(self):
        self.client.force_login(self.boss)
        page = self.client.get(reverse("dashboard:users"))
        self.assertNotContains(page, "bfn3774")
        self.assertNotContains(page, "altisphere-group")
