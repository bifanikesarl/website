"""
Textes du site modifiables depuis l'espace de gestion (modèle PageText).

Chaque entrée : (clé, page/section, description, français, anglais).
Ces valeurs servent de contenu initial (commande « seed_site ») et de
secours si un texte n'existe pas encore en base.
"""

DEFAULT_TEXTS = [
    # --- En-tête et pied de page ---
    ("header_contact_button", "En-tête et pied de page", "Bouton de l'en-tête", "Contactez-nous", "Contact us"),
    ("footer_tagline", "En-tête et pied de page", "Phrase du pied de page", "Sous-traitance multiservices à Lubumbashi. Votre satisfaction est notre préoccupation.", "Multiservice subcontracting in Lubumbashi. Your satisfaction is our concern."),
    ("footer_credit", "En-tête et pied de page", "Sous le copyright — avant « Altis Sphere Group »", "Developed by", "Developed by"),
    ("partners_strip_kicker", "En-tête et pied de page", "Bandeau partenaires — titre", "Ils nous font confiance", "They trust us"),
    ("partners_strip_link", "En-tête et pied de page", "Bandeau partenaires — lien", "Tous nos partenaires", "All our partners"),
    # --- Accueil ---
    ("home_hero_kicker", "Accueil", "Diaporama — surtitre", "Sous-traitance multiservices · Lubumbashi, RDC", "Multiservice subcontracting · Lubumbashi, DRC"),
    ("home_hero_title", "Accueil", "Diaporama — grand titre", "Des solutions intégrées pour vos projets industriels.", "Integrated Solutions for Your Industrial Projects."),
    ("home_hero_body", "Accueil", "Diaporama — texte", "Quinze services organisés en quatre pôles, portés par un personnel qualifié et formé à la sécurité au travail.", "Fifteen services across four business pillars, delivered by qualified staff trained in workplace safety."),
    ("home_hero_cta", "Accueil", "Diaporama — bouton principal", "Découvrir nos services", "Explore our services"),
    ("home_hero_cta2", "Accueil", "Diaporama — bouton secondaire", "Parlons de votre projet", "Discuss your project"),
    ("home_intro_kicker", "Accueil", "Présentation — surtitre", "BIFANIKE SARL", "BIFANIKE SARL"),
    ("home_intro_title", "Accueil", "Présentation — titre", "Qui sommes-nous ?", "Who are we?"),
    ("home_intro_body", "Accueil", "Présentation — texte", "Créée à Lubumbashi, BIFANIKE SARL accompagne les entreprises avec une offre de sous-traitance multiservices et un personnel qualifié, sensibilisé à la sécurité au travail.", "Founded in Lubumbashi, BIFANIKE SARL supports businesses with multiservice subcontracting and qualified staff trained in workplace safety."),
    ("home_slogan", "Accueil", "Présentation — slogan", "« Votre satisfaction est notre préoccupation. »", "“Your satisfaction is our concern.”"),
    ("home_intro_button", "Accueil", "Présentation — bouton", "En savoir plus", "Learn more"),
    ("home_services_kicker", "Accueil", "Pôles — surtitre", "Nos expertises", "Our expertise"),
    ("home_services_title", "Accueil", "Pôles — titre", "Quinze métiers, une vision intégrée", "Fifteen fields, one integrated vision"),
    ("home_services_body", "Accueil", "Pôles — texte", "Quatre pôles rassemblent nos quinze services, des activités minières et industrielles au BTP, à la logistique et aux services.", "Four service pillars bring together fifteen fields, from mining and industry to construction, logistics and support services."),
    ("home_services_button", "Accueil", "Pôles — lien des cartes", "Découvrir le pôle", "Explore this pillar"),
    ("home_why_kicker", "Accueil", "Pourquoi nous — surtitre", "Pourquoi nous choisir", "Why choose us"),
    ("home_why_title", "Accueil", "Pourquoi nous — titre", "Une collaboration pensée pour avancer avec confiance.", "A partnership designed to move forward with confidence."),
    ("home_why_body", "Accueil", "Pourquoi nous — texte", "Un personnel qualifié et formé à la sécurité au travail, avec une attention portée aux exigences de chaque mission.", "Qualified staff trained in workplace safety, with attention to the requirements of every assignment."),
    ("home_projects_kicker", "Accueil", "Réalisations — surtitre", "Réalisations", "Portfolio"),
    ("home_projects_title", "Accueil", "Réalisations — titre", "Des projets qui prennent forme", "Projects taking shape"),
    ("home_projects_body", "Accueil", "Réalisations — texte", "Un aperçu de nos interventions, classées par secteur d’activité.", "A look at our work, organised by business sector."),
    ("home_projects_button", "Accueil", "Réalisations — bouton", "Voir toutes nos réalisations", "View all projects"),
    ("home_commit_kicker", "Accueil", "Engagements — surtitre", "Nos engagements", "Our commitments"),
    ("home_commit_title", "Accueil", "Engagements — titre", "La sécurité et la confiance au cœur de nos missions.", "Safety and trust at the heart of every assignment."),
    ("home_commit_body", "Accueil", "Engagements — texte", "Trois engagements guident chacune de nos interventions.", "Three commitments guide every assignment we take on."),
    # --- Bandeau d'appel ---
    ("cta_kicker", "Bandeau d'appel (bas de page)", "Surtitre", "Votre projet commence ici", "Your project starts here"),
    ("cta_title", "Bandeau d'appel (bas de page)", "Titre", "Vous avez un projet à réaliser ?", "Do you have a project to deliver?"),
    ("cta_body", "Bandeau d'appel (bas de page)", "Texte", "Échangeons sur vos besoins et étudions ensemble les solutions adaptées à votre activité.", "Let’s discuss your needs and identify the solutions best suited to your organization."),
    ("cta_button", "Bandeau d'appel (bas de page)", "Bouton", "Demander une consultation", "Request a consultation"),
    # --- À propos ---
    ("about_hero_kicker", "À propos", "En-tête — surtitre", "À propos", "About us"),
    ("about_hero_title", "À propos", "En-tête — titre", "Une vision intégrée au service de vos ambitions.", "An integrated vision serving your ambitions."),
    ("about_hero_body", "À propos", "En-tête — texte", "Entreprise de sous-traitance créée à Lubumbashi, en République démocratique du Congo. Votre satisfaction est notre préoccupation.", "A subcontracting company founded in Lubumbashi, Democratic Republic of the Congo. Your satisfaction is our concern."),
    ("about_intro_kicker", "À propos", "Présentation — surtitre", "Présentation", "Who we are"),
    ("about_intro_title", "À propos", "Présentation — titre", "Une entreprise congolaise au service des siens", "A Congolese company serving its people"),
    ("about_intro_body", "À propos", "Présentation — texte", "BIFANIKE SARL est une entreprise de sous-traitance qui a vu le jour à Lubumbashi, en République Démocratique du Congo, sous la coordination de Monsieur ILUNGA WA MPUNZI Fiston. Jeune, créatif et ambitieux, il a mis sur pied cette structure pour le bien des Congolais en général et des Katangais en particulier.", "BIFANIKE SARL is a subcontracting company founded in Lubumbashi, Democratic Republic of the Congo, under the coordination of Mr. ILUNGA WA MPUNZI Fiston. Young, creative and ambitious, he built this company for the benefit of the Congolese people in general and the people of Katanga in particular."),
    ("about_mission_title", "À propos", "Mission — titre", "Notre mission", "Our mission"),
    ("about_mission_body", "À propos", "Mission — texte", "Fournir des infrastructures décentes, un logement mérité et rendre des services nobles dans différents domaines, au bénéfice de chaque personne créée à l’image de Dieu.", "To provide decent infrastructure, well-deserved housing and noble services across many fields, for the benefit of every person created in the image of God."),
    ("about_vision_title", "À propos", "Vision — titre", "Notre vision", "Our vision"),
    ("about_vision_body", "À propos", "Vision — texte", "Dieu donne le rêve à l’homme, mais c’est à l’homme de le traduire en réalité. Nous aidons ceux qui nous entourent à concrétiser leurs rêves plutôt que de les laisser disparaître inexploités.", "God gives people the dream, but it is up to them to turn it into reality. We help those around us bring their dreams to life instead of letting them fade away unexplored."),
    ("about_founder_role", "À propos", "Fondateur — fonction", "Fondateur / PDG", "Founder / Chairman & CEO"),
    ("about_founder_name", "À propos", "Fondateur — nom", "ILUNGA WA MPUNZI Fiston", "ILUNGA WA MPUNZI Fiston"),
    ("about_founder_bio", "À propos", "Fondateur — texte", "Jeune, créatif et ambitieux, M. Ilunga Wa Mpunzi Fiston a créé BIFANIKE SARL à Lubumbashi pour contribuer au bien des Congolais en général et des Katangais en particulier.", "Young, creative and ambitious, Mr Ilunga Wa Mpunzi Fiston founded BIFANIKE SARL in Lubumbashi to contribute to the well-being of the Congolese people, and the people of Katanga in particular."),
    ("about_officers_kicker", "À propos", "Officiers — surtitre", "Direction", "Management"),
    ("about_officers_title", "À propos", "Officiers — titre", "Nos officiers", "Our officers"),
    ("about_values_kicker", "À propos", "Engagements — surtitre", "Your satisfaction is our concern", "Your satisfaction is our concern"),
    ("about_values_title", "À propos", "Engagements — titre", "Nos engagements", "Our commitments"),
    ("about_sectors_kicker", "À propos", "Secteurs — surtitre", "Nos secteurs", "Our sectors"),
    ("about_sectors_title", "À propos", "Secteurs — titre", "Une expertise multidisciplinaire", "Multidisciplinary expertise"),
    # --- Services ---
    ("services_hero_kicker", "Services", "En-tête — surtitre", "Nos services", "Our services"),
    ("services_hero_title", "Services", "En-tête — titre", "Des expertises coordonnées pour vos projets.", "Coordinated expertise for your projects."),
    ("services_hero_body", "Services", "En-tête — texte", "Des mines à la maintenance d’usine, un personnel qualifié et formé à la sécurité du travail à chaque étape.", "From mining to plant maintenance, qualified staff trained in workplace safety at every step."),
    ("services_pillar_kicker", "Services", "Surtitre des pôles", "Pôle d’activité", "Service pillar"),
    ("services_button", "Services", "Bouton sous chaque service", "Discuter de ce service", "Discuss this service"),
    ("services_filter_all", "Services", "Filtre — bouton « tous »", "Tous les services", "All services"),
    ("services_projects_button", "Services", "Bouton « réalisations » sous chaque service", "Voir les réalisations", "View our work"),
    # --- Réalisations ---
    ("projects_hero_kicker", "Réalisations", "En-tête — surtitre", "Réalisations", "Portfolio"),
    ("projects_hero_title", "Réalisations", "En-tête — titre", "L’expérience racontée par les projets.", "Experience told through projects."),
    ("projects_hero_body", "Réalisations", "En-tête — texte", "Nos interventions en images, secteur par secteur.", "Our work in pictures, sector by sector."),
    ("projects_filter_all", "Réalisations", "Filtre — bouton « tous »", "Tous les services", "All services"),
    ("projects_service_link", "Réalisations", "Service choisi — lien vers sa fiche", "Découvrir ce service", "About this service"),
    ("projects_empty_title", "Réalisations", "Aucune réalisation — titre", "Aucune réalisation pour le moment", "No projects yet"),
    ("projects_empty_body", "Réalisations", "Aucune réalisation — texte", "Les photos de nos interventions seront bientôt publiées.", "Photos of our work will be published soon."),
    # --- Partenaires ---
    ("partners_hero_kicker", "Partenaires", "En-tête — surtitre", "Partenaires & références", "Partners & references"),
    ("partners_hero_title", "Partenaires", "En-tête — titre", "Des relations au cœur de l’écosystème minier.", "Relationships at the heart of the mining sector."),
    ("partners_hero_body", "Partenaires", "En-tête — texte", "BIFANIKE SARL travaille avec des acteurs du secteur minier et industriel en République démocratique du Congo.", "BIFANIKE SARL works with mining and industrial stakeholders in the Democratic Republic of the Congo."),
    ("partners_kicker", "Partenaires", "Liste — surtitre", "Ils nous font confiance", "They trust us"),
    ("partners_title", "Partenaires", "Liste — titre", "Nos partenaires", "Our partners"),
    ("partners_body", "Partenaires", "Liste — texte", "Des collaborations durables au service de projets exigeants.", "Long-term relationships supporting demanding projects."),
    # --- Offres d'emploi ---
    ("jobs_hero_kicker", "Offres d'emploi", "En-tête — surtitre", "Offres d’emploi", "Careers"),
    ("jobs_hero_title", "Offres d'emploi", "En-tête — titre", "Rejoignez les équipes BIFANIKE.", "Join the BIFANIKE teams."),
    ("jobs_hero_body", "Offres d'emploi", "En-tête — texte", "Consultez nos offres publiées et postulez en ligne avec votre CV et votre lettre de motivation.", "Browse our published openings and apply online with your CV and cover letter."),
    ("jobs_kicker", "Offres d'emploi", "Liste — surtitre", "Recrutement", "Recruitment"),
    ("jobs_title", "Offres d'emploi", "Liste — titre", "Nos offres publiées", "Our published openings"),
    ("jobs_body", "Offres d'emploi", "Liste — texte", "Postulez directement en ligne : joignez votre CV et votre lettre de motivation (PDF ou Word, 5 Mo maximum chacun).", "Apply online: attach your CV and cover letter (PDF or Word, 5 MB max each)."),
    ("jobs_empty_title", "Offres d'emploi", "Aucune offre — titre", "Aucune offre publiée pour le moment", "No openings published at the moment"),
    ("jobs_empty_body", "Offres d'emploi", "Aucune offre — texte", "Revenez bientôt : nos nouvelles offres sont publiées sur cette page.", "Check back soon: new openings are published on this page."),
    # --- Contact ---
    ("contact_hero_kicker", "Contact", "En-tête — surtitre", "Contact", "Contact"),
    ("contact_hero_title", "Contact", "En-tête — titre", "Construisons la suite, ensemble.", "Let’s build what comes next."),
    ("contact_hero_body", "Contact", "En-tête — texte", "Contactez BIFANIKE SARL à Lubumbashi pour discuter de vos besoins et de vos projets.", "Contact BIFANIKE SARL in Lubumbashi to discuss your needs and projects."),
    ("contact_kicker", "Contact", "Formulaire — surtitre", "Nous contacter", "Contact us"),
    ("contact_title", "Contact", "Formulaire — titre", "Parlons de votre prochain projet.", "Let’s discuss your next project."),
    ("contact_body", "Contact", "Formulaire — texte", "Contactez notre équipe pour discuter de vos besoins en sous-traitance et de vos projets.", "Contact our team to discuss your subcontracting needs and projects."),
    # --- Confidentialité ---
    ("privacy_hero_kicker", "Confidentialité", "En-tête — surtitre", "Informations légales", "Legal information"),
    ("privacy_hero_title", "Confidentialité", "En-tête — titre", "Politique de confidentialité", "Privacy policy"),
    ("privacy_hero_body", "Confidentialité", "En-tête — texte", "Comment BIFANIKE SARL traite les informations transmises via ce site.", "How BIFANIKE SARL handles the information you share through this website."),
]

DEFAULTS_BY_KEY = {key: (fr, en) for key, _g, _l, fr, en in DEFAULT_TEXTS}


class Texts(dict):
    """Dictionnaire des textes dans la langue courante ; une clé inconnue renvoie une chaîne vide."""

    def __missing__(self, key):
        return ""


def load_texts(lang):
    from .models import PageText

    stored = {t.key: t for t in PageText.objects.all()}
    out = Texts()
    for key, (fr, en) in DEFAULTS_BY_KEY.items():
        row = stored.get(key)
        if row:
            fr, en = row.fr, row.en
        out[key] = fr if lang == "fr" else (en or fr)
    return out
