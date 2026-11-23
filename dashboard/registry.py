"""
Sections de l'espace de gestion gérées par les écrans génériques (liste / formulaire / suppression).

Pour rendre un nouveau contenu modifiable : créer le modèle, puis ajouter une entrée ici.
"""

from dataclasses import dataclass, field

from website.models import (
    HeroSlide,
    JobOffer,
    LegalSection,
    Officer,
    Partner,
    Service,
    ServicePhoto,
    ServicePillar,
    ValueItem,
)


@dataclass
class Section:
    slug: str
    model: type
    singular: str
    plural: str
    icon: str
    group: str
    fields: list
    columns: list  # (attribut ou méthode, intitulé)
    image: str = ""  # champ image affiché en vignette dans la liste
    filter_field: str = ""  # champ à choix utilisé comme filtre
    search: list = field(default_factory=list)
    ordered: bool = True  # le modèle a un champ « order » (boutons monter / descendre)
    help: str = ""
    inline: dict = None  # photos liées (ex. galerie d'un service)
    title_field: str = "title_fr"
    toggle_field: str = "is_active"  # case « affiché » / « publiée » basculée depuis la liste


SECTIONS = [
    Section(
        slug="diaporama", model=HeroSlide, singular="diapositive", plural="Diaporamas", icon="image", group="Contenu",
        fields=["page", "image", "caption_fr", "caption_en", "order", "is_active"],
        columns=[("caption_fr", "Légende"), ("get_page_display", "Emplacement")],
        image="image", filter_field="page", title_field="caption_fr",
        help="Images du grand diaporama de l'accueil et de l'en-tête de la page Services. Format paysage conseillé (1920 × 1080).",
    ),
    Section(
        slug="poles", model=ServicePillar, singular="pôle", plural="Pôles d'activité", icon="layers", group="Contenu",
        fields=["title_fr", "title_en", "summary_fr", "summary_en", "image", "anchor", "order", "is_active"],
        columns=[("title_fr", "Pôle"), ("service_count", "Services")],
        image="image", search=["title_fr", "title_en"],
        help="Les quatre grandes familles de services (cartes de l'accueil, page Services).",
    ),
    Section(
        slug="services", model=Service, singular="service", plural="Services", icon="briefcase", group="Contenu",
        fields=["pillar", "slug", "title_fr", "title_en", "summary_fr", "summary_en", "detail_fr", "detail_en",
                "points_fr", "points_en", "image", "order", "is_active"],
        columns=[("title_fr", "Service"), ("pillar", "Pôle"), ("photo_count", "Photos")],
        image="image", filter_field="pillar", search=["title_fr", "title_en", "slug"],
        inline={"model": ServicePhoto, "fk": "service", "related": "photos", "label": "Galerie photo (diaporama et album)"},
        help="Chaque service a sa section sur la page Services et son album dans Réalisations.",
    ),
    Section(
        slug="officiers", model=Officer, singular="officier", plural="Officiers", icon="users", group="Contenu",
        fields=["name", "role_fr", "role_en", "image", "image_position", "order", "is_active"],
        columns=[("role_fr", "Rôle"), ("name", "Nom")],
        image="image", title_field="role_fr",
        help="Section « Nos officiers » de la page À propos.",
    ),
    Section(
        slug="partenaires", model=Partner, singular="partenaire", plural="Partenaires", icon="handshake", group="Contenu",
        fields=["name", "logo", "website", "color", "order", "is_active"],
        columns=[("name", "Partenaire"), ("website", "Site web")],
        image="logo", search=["name"], title_field="name",
        help="Logos du bandeau défilant et de la page Partenaires.",
    ),
    Section(
        slug="points-forts", model=ValueItem, singular="point fort", plural="Points forts & engagements", icon="shield", group="Contenu",
        fields=["section", "icon", "title_fr", "title_en", "body_fr", "body_en", "detail_fr", "detail_en", "order", "is_active"],
        columns=[("title_fr", "Titre"), ("get_section_display", "Section")],
        filter_field="section",
        help="Cartes « Pourquoi nous choisir » et « Nos engagements » (accueil) et « Nos engagements » (À propos).",
    ),
    Section(
        slug="confidentialite", model=LegalSection, singular="section", plural="Confidentialité", icon="lock", group="Contenu",
        fields=["title_fr", "title_en", "body_fr", "body_en", "order", "is_active"],
        columns=[("title_fr", "Titre")],
        help="Texte de la page Politique de confidentialité.",
    ),
    Section(
        slug="offres", model=JobOffer, singular="offre d'emploi", plural="Offres d'emploi", icon="file", group="Recrutement",
        fields=["title_fr", "title_en", "slug", "location", "contract_type", "closing_date", "summary_fr", "summary_en",
                "description_fr", "description_en", "is_published"],
        columns=[("title_fr", "Offre"), ("get_contract_type_display", "Contrat"), ("status_label", "État"),
                 ("closing_date", "Date limite"), ("application_count", "Candidatures")],
        filter_field="is_published", search=["title_fr", "title_en", "location"], ordered=False, toggle_field="is_published",
        help="Seules les offres publiées et dont la date limite n'est pas dépassée s'affichent et reçoivent des candidatures.",
    ),
]

BY_SLUG = {s.slug: s for s in SECTIONS}
