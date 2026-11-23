"""
Contenu du site BIFANIKE SARL (français / anglais).

Toutes les données affichées sont ici : coordonnées, services, pôles,
partenaires, officiers, textes des pages. Les images sont des chemins
relatifs au dossier static/ (ex. « img/founder.png ») ou des URL complètes.
"""

COMPANY = {
    "name": "BIFANIKE SARL",
    "rccm": "18-B-00519",
    "address": "N° 2543A, Avenue Lumumba, coin Mahenge, Quartier Industriel, Commune Kampemba, Lubumbashi, RDC",
    "street_address": "N° 2543A, Avenue Lumumba, coin Mahenge, Quartier Industriel",
    "locality": "Lubumbashi",
    "region": "Haut-Katanga",
    "country": "CD",
    "phones": [
        {"display": "+243 97 669 76 77", "value": "+243976697677"},
        {"display": "+243 81 011 40 40", "value": "+243810114040"},
    ],
    "email": "mpunziilunga@gmail.com",
}

SITE_DESCRIPTION = (
    "BIFANIKE SARL, entreprise de sous-traitance multiservices à Lubumbashi (RDC) : "
    "mines, métallurgie, maintenance, génie civil, construction métallique, transport, "
    "logistique, informatique et restauration."
)

LOGO = "img/bifanike-logo.webp"

IMAGES = {
    "hero": "img/field-team.jpeg",
    "logistics": "https://images.unsplash.com/photo-1578575437130-527eed3abbec?auto=format&fit=crop&w=1000&q=85",
    "construction": "https://images.unsplash.com/photo-1611906566714-3ebd58190500?auto=format&fit=crop&w=1000&q=85",
    "energy": "img/electricity-substation.webp",
    "mining": "img/mining-open-pit.webp",
    "miningSiteHero": "img/mining-site-hero.png",
    "miningProcessingPlant": "img/mining-processing-plant.png",
    "heavyEquipment": "img/heavy-equipment.png",
    "metallurgy": "img/metallurgy.jpg",
    "chemistry": "img/chemistry-plant.jpg",
    "maintenance": "img/heavy-machinery-repair.webp",
    "plant": "img/mining-plant-night.webp",
    "transport": "img/transport-trucks.png",
    "supply": "img/spare-parts.png",
    "civil": "img/steel-structure.webp",
    "steel": "img/steel-structure.webp",
    "welding": "img/welding-grinder.webp",
    "electricity": "img/electricity-substation.webp",
    "it": "img/it-services-card.png",
    "procurement": "img/procurement-warehouse.webp",
    "catering": "img/catering-chef.webp",
    "project1": "https://images.unsplash.com/photo-1606964212858-c215029db704?auto=format&fit=crop&w=1200&q=85",
    "founder": "img/founder.png",
    "dg": "img/dg.png",
    "financier": "img/financier.jpg",
    "secretaire": "img/secretaire.png",
    "servicesHero": "img/services-hero.jpg",
}

# Identifiants d'URL en français : /services#slug et /realisations/slug
SERVICE_SLUGS = {
    "mining": "mines",
    "metallurgy": "metallurgie",
    "chemistry": "chimie-industrielle",
    "maintenance": "maintenance",
    "plant": "maintenance-usine",
    "transport": "transports",
    "supply": "fourniture",
    "civil": "genie-civil",
    "steel": "construction-metallique",
    "welding": "soudure",
    "electricity": "electricite-industrielle",
    "it": "informatique",
    "logistics": "logistique",
    "procurement": "approvisionnement",
    "catering": "restauration",
}

COPY = {
    "fr": {
        "heroEyebrow": "Sous-traitance multiservices · Lubumbashi, RDC",
        "heroTitle": "Des solutions intégrées pour vos projets industriels.",
        "heroBody": "Quinze services organisés en quatre pôles, portés par un personnel qualifié et formé à la sécurité au travail.",
        "discover": "Découvrir nos services",
        "talk": "Parlons de votre projet",
        "contact": "Contactez-nous",
        "introTitle": "Qui sommes-nous ?",
        "introBody": "Créée à Lubumbashi, BIFANIKE SARL accompagne les entreprises avec une offre de sous-traitance multiservices et un personnel qualifié, sensibilisé à la sécurité au travail.",
        "learn": "En savoir plus",
        "servicesKicker": "Nos expertises",
        "servicesTitle": "Quinze métiers, une vision intégrée",
        "servicesBody": "Quatre pôles rassemblent nos quinze services, des activités minières et industrielles au BTP, à la logistique et aux services.",
        "projectsTitle": "Des projets qui prennent forme",
        "projectsBody": "Un aperçu de nos interventions, classées par secteur d’activité.",
        "viewProjects": "Voir toutes nos réalisations",
        "ctaTitle": "Vous avez un projet à réaliser ?",
        "ctaBody": "Échangeons sur vos besoins et étudions ensemble les solutions adaptées à votre activité.",
        "consultation": "Demander une consultation",
    },
    "en": {
        "heroEyebrow": "Multiservice subcontracting · Lubumbashi, DRC",
        "heroTitle": "Integrated Solutions for Your Industrial Projects.",
        "heroBody": "Fifteen services across four business pillars, delivered by qualified staff trained in workplace safety.",
        "discover": "Explore our services",
        "talk": "Discuss your project",
        "contact": "Contact us",
        "introTitle": "Who are we?",
        "introBody": "Founded in Lubumbashi, BIFANIKE SARL supports businesses with multiservice subcontracting and qualified staff trained in workplace safety.",
        "learn": "Learn more",
        "servicesKicker": "Our expertise",
        "servicesTitle": "Fifteen fields, one integrated vision",
        "servicesBody": "Four service pillars bring together fifteen fields, from mining and industry to construction, logistics and support services.",
        "projectsTitle": "Projects taking shape",
        "projectsBody": "A look at our work, organised by business sector.",
        "viewProjects": "View all projects",
        "ctaTitle": "Do you have a project to deliver?",
        "ctaBody": "Let’s discuss your needs and identify the solutions best suited to your organization.",
        "consultation": "Request a consultation",
    },
}

SERVICES = [
    {
        "key": "mining",
        "title": {"fr": "Mines", "en": "Mining"},
        "fr": "Un personnel qualifié et formé aux normes de sécurité pour tous vos travaux de mine.",
        "en": "Qualified staff trained to workplace safety standards for all your mining work.",
        "detail": {
            "fr": "La formation en SAFETY et les multiples services déjà rendus confèrent au personnel BIFANIKE une expérience exceptionnelle de la sécurité du travail, un atout pour tout agent de mine. BIFANIKE met également à votre disposition des opérateurs qualifiés d’engins lourds pour vos travaux miniers : tombereaux, pelles hydrauliques et bulldozers.",
            "en": "SAFETY training and the many services already delivered give BIFANIKE staff exceptional experience in workplace safety, a key asset for any mine worker. BIFANIKE also provides qualified heavy equipment operators for your mining work: dump trucks, hydraulic excavators and bulldozers.",
        },
        "points": {
            "fr": ["Personnel formé en SAFETY", "Opérateurs d’engins lourds pour travaux miniers", "Respect des normes de sécurité du travail"],
            "en": ["SAFETY-trained staff", "Heavy equipment operators for mining work", "Compliance with workplace safety standards"],
        },
    },
    {
        "key": "metallurgy",
        "title": {"fr": "Métallurgie", "en": "Metallurgy"},
        "fr": "Des ingénieurs métallurgistes pour tous vos travaux liés à la métallurgie.",
        "en": "Metallurgical engineers for all your metallurgy-related work.",
        "detail": {
            "fr": "BIFANIKE SARL dispose d’une équipe d’ingénieurs métallurgistes à la compétence reconnue. Le génie, l’expérience et la rigueur leur confèrent une parfaite maîtrise des outils métallurgiques, avec un accent constant sur la sécurité du travail.",
            "en": "BIFANIKE SARL has a team of highly skilled metallurgical engineers. Talent, experience and rigour give them full command of metallurgical tools, with a constant focus on workplace safety.",
        },
        "points": {
            "fr": ["Ingénieurs métallurgistes expérimentés", "Maîtrise des outils métallurgiques"],
            "en": ["Experienced metallurgical engineers", "Command of metallurgical tools"],
        },
    },
    {
        "key": "chemistry",
        "title": {"fr": "Chimie industrielle", "en": "Industrial chemistry"},
        "fr": "Des agents expérimentés pour manipuler les produits chimiques en toute sécurité.",
        "en": "Experienced staff to handle chemical products safely.",
        "detail": {
            "fr": "Pour son département chimie, BIFANIKE SARL met à votre disposition des agents et laborantins expérimentés, informés et formés en sécurité du travail, capables de manipuler les produits chimiques sans danger.",
            "en": "For its chemistry department, BIFANIKE SARL provides experienced, well-informed staff and lab technicians trained in workplace safety, able to handle chemical products without risk.",
        },
        "points": {
            "fr": ["Agents et laborantins qualifiés", "Manipulation sécurisée des produits"],
            "en": ["Qualified staff and lab technicians", "Safe handling of chemicals"],
        },
    },
    {
        "key": "maintenance",
        "title": {"fr": "Maintenance", "en": "Maintenance"},
        "fr": "Maintenance et réparation de vos engins lourds et machines d’exploitation minière.",
        "en": "Maintenance and repair of your heavy equipment and mining machinery.",
        "detail": {
            "fr": "Avec BIFANIKE SARL, la maintenance de tous vos engins lourds est garantie grâce au travail et à l’efficacité de son personnel. Nous proposons également une main-d’œuvre expérimentée pour la maintenance et la réparation de toute autre machine d’exploitation minière.",
            "en": "With BIFANIKE SARL, the maintenance of all your heavy equipment is guaranteed by the dedication and efficiency of our staff. We also provide experienced labour for the maintenance and repair of any other mining machinery.",
        },
        "points": {
            "fr": ["Engins lourds", "Machines d’exploitation minière"],
            "en": ["Heavy equipment", "Mining machinery"],
        },
    },
    {
        "key": "plant",
        "title": {"fr": "Maintenance usine", "en": "Plant maintenance"},
        "fr": "Maintenance de vos installations, usines et équipements.",
        "en": "Maintenance of your facilities, plants and equipment.",
        "detail": {
            "fr": "Même dans la maintenance de vos installations, de vos usines et de vos équipements, nous sommes toujours prêts à vous accompagner pour garder votre milieu professionnel pleinement opérationnel.",
            "en": "From facilities and plants to equipment, we are always ready to support you in keeping your workplace fully operational.",
        },
        "points": {
            "fr": ["Installations et usines", "Équipements industriels"],
            "en": ["Facilities and plants", "Industrial equipment"],
        },
    },
    {
        "key": "transport",
        "title": {"fr": "Transports", "en": "Transport"},
        "fr": "Le transport de vos biens, en toute légalité et en toute sécurité.",
        "en": "Transport of your goods, fully legal and fully safe.",
        "detail": {
            "fr": "BIFANIKE assure en toute légalité et en toute sécurité le transport de tous vos biens : produits miniers, personnel, marchandises et tout autre objet, grâce à son équipe de chauffeurs bien formés.",
            "en": "BIFANIKE provides fully legal and safe transport for all your goods: mining products, staff, merchandise and any other items, thanks to its team of well-trained drivers.",
        },
        "points": {
            "fr": ["Produits miniers, personnel et marchandises", "Chauffeurs bien formés"],
            "en": ["Mining products, staff and merchandise", "Well-trained drivers"],
        },
    },
    {
        "key": "supply",
        "title": {"fr": "Fourniture des produits", "en": "Product supply"},
        "fr": "Engins, pièces de rechange, matériaux et équipements de qualité.",
        "en": "Machinery, spare parts, materials and quality equipment.",
        "detail": {
            "fr": "Au-delà de ses services, BIFANIKE fournit des biens et produits indispensables : engins pour les mines et leurs pièces de rechange, matériaux de construction, matériel électrique, mobilier de bureau et bien d’autres produits de qualité. Grâce à l’expérience acquise, nous proposons aussi en sous-traitance un personnel qualifié dans le domaine demandé, un vrai gain de productivité et de temps.",
            "en": "Beyond its services, BIFANIKE supplies essential goods and products: mining machinery and spare parts, construction materials, electrical supplies, office furniture and many other quality products. Drawing on our experience, we also subcontract qualified staff in the field you need, a real gain in productivity and time.",
        },
        "points": {
            "fr": ["Engins miniers et pièces de rechange", "Matériaux de construction et électriques", "Sous-traitance de personnel qualifié"],
            "en": ["Mining machinery and spare parts", "Construction and electrical materials", "Qualified staff subcontracting"],
        },
    },
    {
        "key": "civil",
        "title": {"fr": "Génie civil", "en": "Civil engineering"},
        "fr": "Conception, réalisation et réhabilitation d’ouvrages et d’infrastructures.",
        "en": "Design, construction and rehabilitation of structures and infrastructure.",
        "detail": {
            "fr": "Nos ingénieurs assurent la conception, la réalisation, l’exploitation et la réhabilitation d’ouvrages et d’infrastructures, pour répondre aux besoins de la société tout en garantissant la sécurité du public et la protection de l’environnement. Nous construisons en béton et en moellon des maisons solides, durables et performantes.",
            "en": "Our engineers handle the design, construction, operation and rehabilitation of structures and infrastructure, meeting society’s needs while ensuring public safety and environmental protection. We build solid, durable and efficient houses in concrete and rubble stone.",
        },
        "points": {
            "fr": ["Construction en béton et en moellon", "Sécurité du public et respect de l’environnement"],
            "en": ["Concrete and rubble-stone construction", "Public safety and environmental care"],
        },
    },
    {
        "key": "steel",
        "title": {"fr": "Construction métallique", "en": "Steel construction"},
        "fr": "Construction et montage de bâtiments, hangars et entrepôts métalliques.",
        "en": "Construction and assembly of steel buildings, hangars and warehouses.",
        "detail": {
            "fr": "BIFANIKE SARL est spécialisée dans la construction et le montage de bâtiments métalliques. Fondée sur un principe constructif éprouvé, notre méthode de fabrication de bâtiments, hangars et entrepôts nous permet de contrôler chaque étape de la conception. Nos matières premières sont rigoureusement choisies pour vous garantir la qualité.",
            "en": "BIFANIKE SARL delivers steel buildings, hangars and warehouses, from preparation through assembly. Materials and work are selected and carried out to meet each project's requirements and site safety instructions.",
        },
        "points": {
            "fr": ["Bâtiments, hangars et entrepôts", "Qualité des matériaux et sécurité du chantier"],
            "en": ["Buildings, hangars and warehouses", "Material quality and worksite safety"],
        },
    },
    {
        "key": "welding",
        "title": {"fr": "Soudure", "en": "Welding"},
        "fr": "Assemblage permanent et durable de vos pièces métalliques.",
        "en": "Permanent, durable assembly of your metal parts.",
        "detail": {
            "fr": "BIFANIKE réalise des travaux de soudure pour assembler des pièces et des structures métalliques selon les plans, les matériaux et les exigences de chaque chantier. Les interventions sont préparées dans le respect des consignes de sécurité du site.",
            "en": "BIFANIKE carries out welding to join metal parts and structures according to each site's plans, materials and requirements. Work is prepared in accordance with the site's safety instructions.",
        },
        "points": {
            "fr": ["Assemblage de pièces et structures métalliques", "Consignes de sécurité adaptées au chantier"],
            "en": ["Joining metal parts and structures", "Worksite-specific safety instructions"],
        },
    },
    {
        "key": "electricity",
        "title": {"fr": "Électricité industrielle", "en": "Industrial electricity"},
        "fr": "Modernisation et entretien des réseaux électriques industriels.",
        "en": "Modernisation and upkeep of industrial power networks.",
        "detail": {
            "fr": "BIFANIKE intervient sur des réseaux et installations électriques industriels dans le Grand Katanga. Les travaux sont définis selon le cahier des charges du client et réalisés en tenant compte des consignes de sécurité du site.",
            "en": "BIFANIKE works on industrial electrical networks and installations in Greater Katanga. Work is scoped to the client's specifications and carried out in line with site safety instructions.",
        },
        "points": {
            "fr": ["Réseaux et installations électriques industriels", "Interventions dans le Grand Katanga"],
            "en": ["Industrial electrical networks and installations", "Work across Greater Katanga"],
        },
    },
    {
        "key": "it",
        "title": {"fr": "Informatique", "en": "IT services"},
        "fr": "Réseaux, administration système et maintenance informatique.",
        "en": "Networking, system administration and IT maintenance.",
        "detail": {
            "fr": "BIFANIKE conçoit, installe et sécurise vos réseaux informatiques : câblage, Wi-Fi, équipements actifs, pare-feu et accès à distance. Nos techniciens assurent l’administration de vos systèmes et serveurs (comptes utilisateurs, messagerie, sauvegardes, mises à jour et sécurité) ainsi que la maintenance préventive et curative de votre parc informatique : ordinateurs, imprimantes, scanners et barrières automatiques. Nous installons et configurons également des pointeuses biométriques (empreinte digitale, reconnaissance faciale, badge) pour le suivi des présences de votre personnel, avec le paramétrage du logiciel et l’export des rapports. L’offre comprend aussi la programmation et la conception de systèmes.",
            "en": "BIFANIKE designs, installs and secures your computer networks: cabling, Wi-Fi, active equipment, firewalls and remote access. Our technicians handle the administration of your systems and servers (user accounts, email, backups, updates and security) as well as preventive and corrective maintenance of your IT equipment: computers, printers, scanners and automatic barriers. We also install and configure biometric attendance machines (fingerprint, face recognition, badge) to track staff attendance, including software setup and report exports. Services also include software development and systems design.",
        },
        "points": {
            "fr": ["Réseaux informatiques : installation, câblage, Wi-Fi et sécurité", "Administration système : serveurs, comptes, messagerie et sauvegardes", "Maintenance préventive et curative du parc informatique", "Pointeuses biométriques pour le suivi des présences", "Programmation et conception de systèmes"],
            "en": ["Computer networks: installation, cabling, Wi-Fi and security", "System administration: servers, accounts, email and backups", "Preventive and corrective maintenance of IT equipment", "Biometric attendance machines for staff time tracking", "Software development and systems design"],
        },
    },
    {
        "key": "logistics",
        "title": {"fr": "Logistique", "en": "Logistics"},
        "fr": "Coordination logistique et soutien opérationnel de vos activités.",
        "en": "Logistics coordination and operational support for your activities.",
        "detail": {
            "fr": "BIFANIKE SARL organise la logistique de vos opérations : planification des flux, coordination des transports et suivi des livraisons, pour que vos équipes et vos sites disposent du nécessaire au bon moment.",
            "en": "BIFANIKE SARL organises the logistics of your operations: flow planning, transport coordination and delivery tracking, so your teams and sites have what they need at the right time.",
        },
        "points": {
            "fr": ["Planification et coordination des flux", "Suivi des livraisons"],
            "en": ["Flow planning and coordination", "Delivery tracking"],
        },
    },
    {
        "key": "procurement",
        "title": {"fr": "Approvisionnement", "en": "Procurement"},
        "fr": "Livrer vos marchandises au bon moment, au bon prix et au meilleur coût.",
        "en": "Delivering your goods at the right time, price and cost.",
        "detail": {
            "fr": "L’approvisionnement repose sur deux flux : le flux administratif (données, ordres, commandes, factures) et le flux physique, qui achemine le bien jusqu’au demandeur par bateau, avion, camion ou chemin de fer. Notre règle première : livrer la marchandise au bon moment, au bon prix et au meilleur coût, selon votre choix.",
            "en": "Procurement relies on two flows: the administrative flow (data, orders, purchase orders, invoices) and the physical flow, which brings goods to the client by sea, air, road or rail. Our first rule: deliver goods at the right time, at the right price and at the best cost, as you choose.",
        },
        "points": {
            "fr": ["Gestion administrative des commandes", "Acheminement par mer, air, route ou rail"],
            "en": ["Administrative order management", "Shipping by sea, air, road or rail"],
        },
    },
    {
        "key": "catering",
        "title": {"fr": "Restauration", "en": "Catering"},
        "fr": "La restauration de votre personnel, avec une satisfaction sans faille.",
        "en": "Catering for your staff, with unfailing satisfaction.",
        "detail": {
            "fr": "Pour la restauration de tout votre personnel, BIFANIKE SARL répond à chaque demande culinaire en garantissant une satisfaction sans faille. Car notre devise reste : « Your satisfaction is our concern ».",
            "en": "For all your staff catering, BIFANIKE SARL meets every culinary request while guaranteeing unfailing satisfaction. Because our motto remains: “Your satisfaction is our concern”.",
        },
        "points": {
            "fr": ["Repas pour le personnel", "Réponse à chaque demande culinaire"],
            "en": ["Staff meals", "Every culinary request met"],
        },
    },
]

SERVICE_PILLARS = [
    {
        "key": "mines-industrie",
        "title": {"fr": "Mines & Industrie", "en": "Mining & Industry"},
        "summary": {
            "fr": "Des équipes qualifiées pour les activités minières, industrielles et la maintenance des équipements.",
            "en": "Qualified teams for mining and industrial operations and equipment maintenance.",
        },
        "image": IMAGES["mining"],
        "services": ["mining", "metallurgy", "chemistry", "maintenance", "plant"],
    },
    {
        "key": "btp-construction",
        "title": {"fr": "BTP & Construction", "en": "Construction"},
        "summary": {
            "fr": "Génie civil, structures métalliques, soudure et électricité industrielle.",
            "en": "Civil engineering, steel structures, welding and industrial electricity.",
        },
        "image": IMAGES["civil"],
        "services": ["civil", "steel", "welding", "electricity"],
    },
    {
        "key": "logistique-fourniture",
        "title": {"fr": "Logistique & Fourniture", "en": "Logistics & Supply"},
        "summary": {
            "fr": "Transport, coordination des flux, approvisionnement et fourniture de produits.",
            "en": "Transport, flow coordination, procurement and product supply.",
        },
        "image": IMAGES["logistics"],
        "services": ["transport", "logistics", "procurement", "supply"],
    },
    {
        "key": "services",
        "title": {"fr": "Services", "en": "Services"},
        "summary": {
            "fr": "Solutions informatiques et restauration pour accompagner vos opérations.",
            "en": "IT solutions and catering to support your operations.",
        },
        "image": IMAGES["it"],
        "services": ["it", "catering"],
    },
]

# Photos supplémentaires affichées en diaporama sur la page Services
GALLERIES = {
    "mining": [
        "img/mining-open-pit.webp",
        "img/heavy-equipment.png",
        "img/mining-processing-plant.png",
        "img/mining-plant-night.webp",
    ],
    "metallurgy": ["img/metallurgy-2.jpg", "img/metallurgy.jpg"],
    "it": ["img/it.jpg", "img/it-2.jpg", "img/it-3.jpg", "img/it-4.jpg", "img/it-5.jpg"],
}

HERO_SLIDES = [
    {"key": "miningSiteHero", "fr": "Opérations minières", "en": "Mining site operations"},
    {"key": "heavyEquipment", "fr": "Fourniture d’engins lourds", "en": "Heavy equipment supply"},
    {"key": "energy", "fr": "Électricité industrielle", "en": "Industrial electricity"},
    {"key": "miningProcessingPlant", "fr": "Usine de traitement minier", "en": "Mining processing plant"},
    {"key": "logistics", "fr": "Logistique & transport", "en": "Logistics & transport"},
    {"key": "construction", "fr": "Construction & infrastructures", "en": "Construction & infrastructure"},
]

SERVICES_HERO_PHOTOS = [
    "img/it-services-card.png",
    "img/it-services-work.png",
    "img/services-hero-extra-1.jpg",
    "img/services-hero-extra-2.jpg",
]

HOME_VALUES = {
    "fr": [
        ("method", "Approche professionnelle", "Une méthode structurée, adaptée à chaque contexte."),
        ("integrated", "Offre intégrée", "Quatre secteurs complémentaires réunis."),
        ("safety", "Culture sécurité", "Respect des consignes HSE et port des équipements de protection individuelle."),
        ("client", "Orientation client", "Vos besoins guident chaque décision."),
    ],
    "en": [
        ("method", "Professional approach", "A structured method adapted to each context."),
        ("integrated", "Integrated offering", "Four complementary sectors combined."),
        ("safety", "Safety culture", "HSE requirements and appropriate PPE are integral to operations."),
        ("client", "Client focus", "Your needs guide each decision."),
    ],
}

COMMITMENTS = {
    "fr": [
        {"title": "Formation SAFETY", "body": "Le personnel est formé et sensibilisé à la sécurité au travail, un engagement particulièrement important sur les sites miniers.", "detail": "Sécurité au travail", "icon": "safety-worker"},
        {"title": "Personnel qualifié", "body": "Des équipes et des profils spécialisés accompagnent les besoins opérationnels dans plusieurs secteurs d’activité.", "detail": "Sous-traitance multiservices", "icon": "skills"},
        {"title": "Relations durables", "body": "BIFANIKE souhaite construire des collaborations de long terme avec ses clients, les entreprises et les institutions.", "detail": "Partenariat", "icon": "trust"},
    ],
    "en": [
        {"title": "SAFETY training", "body": "Staff are trained and made aware of workplace safety, an especially important commitment on mining sites.", "detail": "Workplace safety", "icon": "safety-worker"},
        {"title": "Qualified staff", "body": "Teams and specialist profiles support operational needs across multiple sectors.", "detail": "Multiservice subcontracting", "icon": "skills"},
        {"title": "Long-term relationships", "body": "BIFANIKE aims to build lasting relationships with clients, businesses and institutions.", "detail": "Partnership", "icon": "trust"},
    ],
}

ABOUT_VALUES = [
    {"icon": "building", "fr": ("Infrastructures & logement", "Des infrastructures décentes et un logement mérité pour chacun."), "en": ("Infrastructure & housing", "Decent infrastructure and well-deserved housing for everyone.")},
    {"icon": "growth", "fr": ("Croissance de nos clients", "Partenaire, BIFANIKE vous aide à développer votre activité dans tous les domaines."), "en": ("Our clients' growth", "As your partner, BIFANIKE helps you grow your business in every field.")},
    {"icon": "network", "fr": ("Relations durables", "Une relation longue avec nos clients, les entreprises, ONG, ONGD, le gouvernement provincial et notre pays."), "en": ("Lasting relationships", "Long-term ties with our clients, companies, NGOs, the provincial government and our country.")},
    {"icon": "solidarity", "fr": ("Partage & solidarité", "Aider le plus grand nombre de citoyens à partager leurs matériels."), "en": ("Sharing & solidarity", "Helping as many citizens as possible to share their equipment.")},
]

OFFICERS = [
    {"image": IMAGES["founder"], "fr": "PDG", "en": "Chairman & CEO", "position": "center 25%"},
    {"image": IMAGES["dg"], "fr": "Directeur général", "en": "Managing Director", "position": "center 45%"},
    {"image": IMAGES["financier"], "fr": "Financier", "en": "Finance Officer", "position": "center 20%"},
    {"image": IMAGES["secretaire"], "fr": "Secrétaire", "en": "Secretary", "position": "center 25%"},
]

PARTNERS = [
    {"name": "Kisanfu Mining", "logo": "img/partners/kisanfu-sas.png", "color": "#238332"},
    {"name": "Somika", "logo": "img/partners/somika-new.png", "color": "#374151"},
    {"name": "Mining Mineral Resource", "logo": "img/partners/mmr.png", "color": "#2465a8"},
    {"name": "MES – Mining Engineering Services", "logo": "img/partners/mes.jpg", "color": "#52616b"},
    {"name": "Iverland Mining Congo SARL", "logo": "img/iverland-mining.jpg", "color": "#29766f"},
    {"name": "MCS", "logo": "img/partners/mcs.png", "color": "#314e70"},
    {"name": "Partenaire", "logo": "img/partners/partner-m.jpg", "color": "#2465a8"},
]


def privacy_sections():
    c = COMPANY
    return [
        {
            "title": {"fr": "Responsable du traitement", "en": "Data controller"},
            "body": {
                "fr": f"BIFANIKE SARL (RCCM {c['rccm']}), {c['address']}. Contact : {c['email']}.",
                "en": f"BIFANIKE SARL (trade register RCCM {c['rccm']}), {c['address']}. Contact: {c['email']}.",
            },
        },
        {
            "title": {"fr": "Données collectées", "en": "Data collected"},
            "body": {
                "fr": "Uniquement les informations que vous saisissez dans le formulaire de contact : nom, entreprise, email, téléphone, sujet et message. Le site ne crée pas de compte et n’utilise pas de cookies publicitaires ni de mesure d’audience. Il garde seulement votre choix de langue (cookie) et de mode jour/nuit (dans votre navigateur).",
                "en": "Only the information you enter in the contact form: name, company, email, phone, subject and message. The site creates no account and uses no advertising or analytics cookies. It only stores your language choice (cookie) and light/dark mode choice (in your browser).",
            },
        },
        {
            "title": {"fr": "Candidatures", "en": "Job applications"},
            "body": {
                "fr": "Lorsque vous postulez à une offre, nous recevons votre nom, votre email, votre téléphone, votre message, votre CV et votre lettre de motivation. Ces documents ne sont jamais publiés : seules les personnes chargées du recrutement y ont accès, uniquement pour étudier votre candidature.",
                "en": "When you apply for an opening, we receive your name, email, phone number, message, CV and cover letter. These documents are never published: only the people in charge of recruitment can access them, solely to review your application.",
            },
        },
        {
            "title": {"fr": "Finalités du traitement", "en": "Purpose"},
            "body": {
                "fr": "Ces informations servent à répondre à votre demande et, le cas échéant, à assurer le suivi de la relation commerciale. Elles ne sont ni vendues ni cédées à des tiers.",
                "en": "This information is used to answer your request and, where relevant, to follow up on the business relationship. It is never sold or passed on to third parties.",
            },
        },
        {
            "title": {"fr": "Conservation et sécurité", "en": "Retention and security"},
            "body": {
                "fr": "Les données sont conservées le temps nécessaire au traitement de votre demande et au suivi de la relation commerciale. Seules les personnes chargées de vous répondre y ont accès. Les polices de caractères du site sont chargées depuis les serveurs de Google.",
                "en": "Data is kept for as long as needed to handle your request and follow up on the business relationship. Only the people in charge of answering you can access it. The site's fonts are loaded from Google's servers.",
            },
        },
        {
            "title": {"fr": "Vos droits", "en": "Your rights"},
            "body": {
                "fr": f"Vous pouvez demander à consulter, corriger ou supprimer vos données en écrivant à {c['email']}.",
                "en": f"You can ask to access, correct or delete your data by writing to {c['email']}.",
            },
        },
    ]
