# BIFANIKE SARL — site Django

Le site public de BIFANIKE SARL est une application **Django** (templates HTML + CSS + JavaScript simple, sans React). Tout son contenu est en base de données et se modifie depuis l'**espace de gestion** `/gestion/` (l'administration Django n'est plus utilisée).

## Lancer le site en local

```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_site          # importe le contenu initial (une seule fois)
python manage.py createsuperuser    # compte pour se connecter à /gestion/
python manage.py runserver 8000
```

`seed_site --reset` efface et recrée tout le contenu éditable (jamais les offres, candidatures ni messages).

## Structure

- `bifanike/settings.py` - Réglages ; valeurs de production dans les variables d'environnement (voir `.env.example`)
- `bifanike/urls.py` - `/gestion/` (espace de gestion) + site public ; sert `media/` en développement
- `website/middleware.py` - Mode maintenance ; `AdminHostMiddleware` : si `DJANGO_ADMIN_HOST` est défini (production : `espace-bfn7.bifanikesarl.com`), la gestion ne répond que sur ce sous-domaine (404 sur le site public, `noindex` partout)
- `website/models.py` - Modèles : contenu éditable (`SiteSettings`, `PageText`, `HeroSlide`, `ServicePillar`, `Service`, `ServicePhoto`, `Officer`, `Partner`, `ValueItem`, `LegalSection`), recrutement (`JobOffer`, `JobApplication`) et `ContactMessage`
- `website/texts.py` - Liste des textes éditables (clé, page, description, FR, EN). Les gabarits les affichent avec `{{ txt.<clé> }}`. Ajouter un texte = ajouter une ligne ici (il apparaît automatiquement dans la gestion).
- `website/i18n.py` - Langue (cookie `bifanike-lang`) et lecture du contenu en base, déjà traduit
- `website/views.py` / `urls.py` - Pages publiques (adresses en français : `/a-propos`, `/services`, `/partenaires`, `/realisations` (avec `?service=<slug>` : photos d'un seul service, lien « Voir les réalisations » de la page Services), `/realisations/<slug>`, `/offres-emploi/<slug>`, `/contact`, `/confidentialite`, `/sitemap.xml`, `/robots.txt`)
- `website/content.py` - Contenu d'origine, utilisé seulement par `seed_site`
- `website/management/commands/seed_site.py` - Import du contenu initial
- `dashboard/` - Espace de gestion :
  - `registry.py` - Sections gérées par les écrans génériques (liste, formulaire, suppression, affichage, ordre). Rendre un nouveau modèle modifiable = ajouter une entrée ici.
  - `views.py` - Tableau de bord, écrans génériques, réglages, textes, candidatures (CV/lettres privés), messages, utilisateurs, mot de passe
  - `templates/dashboard/`, `static/dashboard/` - Gabarits, style et scripts de la gestion
- `templates/` - Gabarits du site public (`base.html`, `partials/`, `pages/`)
- `static/css/site.css` - Style principal du site (ne pas modifier à la main) ; `static/css/django.css` - ajustements
- `static/js/site.js` - Interactions du site public
- `media/` - Images envoyées depuis la gestion (publiques) ; `private_media/` - CV et lettres (jamais servis publiquement)
- Tests : `python manage.py test`
- `deploy/` - Mise en production (Gunicorn + Nginx + PostgreSQL) : `install.sh`, `update.sh`, fichiers systemd et Nginx. Mode d'emploi : `DEPLOIEMENT.md`

## Règles

- Tout texte affiché existe en français et en anglais ; si l'anglais est vide, le français s'affiche.
- Ne pas écrire de contenu en dur dans les gabarits publics : passer par `website/texts.py` ou un modèle géré dans `dashboard/registry.py`.
- En production, le serveur web doit servir `MEDIA_ROOT` à l'adresse `/media/` et ne jamais exposer `private_media/`.
