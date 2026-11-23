from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.db import models
from django.forms import modelform_factory, inlineformset_factory

from website.models import SiteSettings

from . import permissions


class ImageInput(forms.ClearableFileInput):
    """Champ image avec aperçu, bouton de remplacement et case « supprimer »."""

    template_name = "dashboard/widgets/image_input.html"

    def __init__(self, attrs=None):
        attrs = {"accept": "image/*", **(attrs or {})}
        super().__init__(attrs)


def _widget_for(db_field, **kwargs):
    if isinstance(db_field, models.FileField):
        return ImageInput()
    if isinstance(db_field, models.DateField):
        return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
    if isinstance(db_field, models.TextField):
        return forms.Textarea(attrs={"rows": 5})
    if db_field.name == "color":
        return forms.TextInput(attrs={"type": "color"})
    return None


def formfield_callback(db_field, **kwargs):
    widget = _widget_for(db_field)
    if widget is not None:
        kwargs["widget"] = widget
    return db_field.formfield(**kwargs)


def model_form(model, fields):
    return modelform_factory(model, fields=fields, formfield_callback=formfield_callback)


def photo_formset(parent, child, fk):
    return inlineformset_factory(
        parent, child, fk_name=fk, fields=["image", "order", "is_active"],
        extra=3, can_delete=True, formfield_callback=formfield_callback,
    )


SETTINGS_GROUPS = [
    ("Entreprise", ["company_name", "rccm", "site_description"]),
    ("Coordonnées", ["address", "street_address", "locality", "region", "country",
                     "phone1_display", "phone1_value", "phone2_display", "phone2_value", "email", "notification_email"]),
    ("Logo et photos", ["logo", "founder_image", "team_image"]),
    ("Images des en-têtes de page", ["about_hero", "services_hero", "projects_hero", "partners_hero",
                                     "jobs_hero", "contact_hero", "privacy_hero"]),
]

SettingsForm = modelform_factory(
    SiteSettings,
    fields=[f for _, group in SETTINGS_GROUPS for f in group],
    formfield_callback=formfield_callback,
)


class LoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("Ce compte n'a pas accès à l'espace de gestion.", code="no_access")


User = get_user_model()


class UserForm(forms.ModelForm):
    """Fiche d'un compte. `actor` = compte connecté : il décide des cases proposées
    (voir dashboard/permissions.py)."""

    password = forms.CharField(
        label="mot de passe", required=False, widget=forms.PasswordInput(render_value=False),
        help_text="Laisser vide pour ne pas le changer. 8 caractères minimum.",
    )
    is_principal = forms.BooleanField(
        label="administrateur principal (gère les administrateurs et les utilisateurs)", required=False,
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "is_active", "is_superuser"]
        labels = {
            "username": "identifiant",
            "first_name": "prénom",
            "last_name": "nom",
            "email": "email",
            "is_active": "compte actif",
            "is_superuser": "administrateur (gère aussi les utilisateurs)",
        }
        help_texts = {"username": "", "is_superuser": "", "is_active": ""}

    def __init__(self, *args, actor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        if not self.instance.pk:
            self.fields["password"].required = True
            self.fields["password"].help_text = "8 caractères minimum."
        if permissions.can_name_principal(actor):
            # Seuls le propriétaire et les super administrateurs nomment (ou retirent) un administrateur principal
            self.fields["is_principal"].initial = bool(
                self.instance.pk and self.instance.groups.filter(name=permissions.PRINCIPAL_GROUP).exists()
            )
        else:
            del self.fields["is_principal"]
        if self.instance.pk and self.instance.username in permissions.RESERVED_USERNAMES:
            # Propriétaire et super administrateurs gardent leur identifiant (il définit leur niveau) et leurs droits
            self.fields["username"].disabled = True
            self.fields["username"].help_text = "Identifiant réservé : il ne peut pas être changé."
            del self.fields["is_superuser"]
            self.fields.pop("is_principal", None)

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if username != self.instance.username and not permissions.can_take_username(self.actor, username):
            raise forms.ValidationError("Cet identifiant est réservé.")
        return username

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password, self.instance)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True  # tout compte créé ici accède à la gestion
        if user.username in permissions.RESERVED_USERNAMES or self.cleaned_data.get("is_principal"):
            user.is_superuser = True  # un administrateur principal ou super est forcément administrateur
        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            self.save_principal(user)
        return user

    def save_principal(self, user):
        if "is_principal" not in self.fields:
            return
        group, _ = Group.objects.get_or_create(name=permissions.PRINCIPAL_GROUP)
        if self.cleaned_data.get("is_principal"):
            user.groups.add(group)
        else:
            user.groups.remove(group)


class MaintenanceForm(forms.ModelForm):
    """Interrupteur du mode maintenance (réservé à MAINTENANCE_ADMINS)."""

    class Meta:
        model = SiteSettings
        fields = ["maintenance_enabled", "maintenance_message_fr", "maintenance_message_en"]
        labels = {
            "maintenance_enabled": "couper le site (maintenance)",
            "maintenance_message_fr": "message affiché (français)",
            "maintenance_message_en": "message affiché (anglais)",
        }
        widgets = {
            "maintenance_message_fr": forms.Textarea(attrs={"rows": 4}),
            "maintenance_message_en": forms.Textarea(attrs={"rows": 4}),
        }
