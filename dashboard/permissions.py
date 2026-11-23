"""Droits particuliers de l'espace de gestion.

1. Niveaux des comptes (gestion des utilisateurs), du plus haut au plus bas
   - Propriétaire (OWNERS, ex. bfn3774) : tous les droits sur tous les comptes.
     Invisible pour tous les autres comptes, super administrateurs compris.
   - Super administrateurs (SUPER_ADMINS, ex. altisphere-group) : gèrent tous les comptes
     sauf le propriétaire (qu'ils ne voient pas) ; nomment les administrateurs principaux.
     Invisibles pour les niveaux inférieurs.
   - Administrateurs principaux (groupe PRINCIPAL_GROUP, ex. Christian) : créent, modifient et
     suppriment les administrateurs ordinaires et les utilisateurs simples.
   - Administrateurs ordinaires (case « administrateur ») : créent des comptes ; modifient et
     suppriment seulement les utilisateurs simples.
   - Utilisateurs simples (éditeurs) : aucune gestion des comptes.
   Chacun peut toujours modifier son propre compte (sans retirer ses propres droits).
   Les identifiants du propriétaire et des super administrateurs sont réservés.

2. Services réservés : seuls certains comptes peuvent les modifier.
3. Mode maintenance : seuls certains comptes peuvent couper le site.
"""

OWNERS = {"bfn3774"}
SUPER_ADMINS = {"altisphere-group"}
PRINCIPAL_GROUP = "Administrateurs principaux"

OWNER, SUPER, PRINCIPAL, ADMIN, EDITOR = 0, 1, 2, 3, 4
LEVEL_LABELS = {
    OWNER: "Propriétaire",
    SUPER: "Super administrateur",
    PRINCIPAL: "Administrateur principal",
    ADMIN: "Administrateur",
    EDITOR: "Éditeur",
}
RESERVED_USERNAMES = {name: OWNER for name in OWNERS} | {name: SUPER for name in SUPER_ADMINS}


def level(user):
    if not (user and user.is_authenticated):
        return EDITOR + 1
    name = user.get_username()
    if name in RESERVED_USERNAMES:
        return RESERVED_USERNAMES[name]
    if user.is_superuser and user.groups.filter(name=PRINCIPAL_GROUP).exists():
        return PRINCIPAL
    if user.is_superuser:
        return ADMIN
    return EDITOR


def is_super_admin(user):
    """Propriétaire ou super administrateur (les deux niveaux les plus hauts)."""
    return level(user) <= SUPER


def can_name_principal(user):
    return level(user) <= SUPER


def can_take_username(actor, username):
    """Un identifiant réservé ne peut être donné que par un compte de même niveau ou plus haut."""
    reserved = RESERVED_USERNAMES.get(username)
    return reserved is None or level(actor) <= reserved


def can_manage_users(user):
    """Accès à l'écran Utilisateurs."""
    return is_super_admin(user) or bool(user and user.is_superuser)


def can_see(actor, target):
    """Le propriétaire et les super administrateurs ne sont visibles que d'un niveau égal ou supérieur."""
    target_level = level(target)
    return target_level > SUPER or level(actor) <= target_level


def can_edit(actor, target):
    if target.pk == actor.pk:
        return True
    actor_level, target_level = level(actor), level(target)
    if actor_level == OWNER:
        return True
    if actor_level == SUPER:
        return target_level >= PRINCIPAL
    if actor_level == PRINCIPAL:
        return target_level in (ADMIN, EDITOR)
    if actor_level == ADMIN:
        return target_level == EDITOR
    return False


def can_delete(actor, target):
    return target.pk != actor.pk and can_edit(actor, target)


def visible_users(actor, queryset):
    actor_level = level(actor)
    if actor_level == OWNER:
        return queryset
    hidden = OWNERS if actor_level == SUPER else OWNERS | SUPER_ADMINS
    return queryset.exclude(username__in=hidden)


# --------------------------------------------------------------------------- services réservés
RESTRICTED_SERVICES = {
    "informatique": {"altisphere-group", "bfn3774"},
}

LOCKED_MESSAGE = "Le service « {name} » est réservé : seuls certains comptes peuvent le modifier."


def is_locked(section_slug, obj, user):
    """True si `user` n'a pas le droit de modifier `obj` dans la section `section_slug`."""
    if section_slug != "services" or obj is None:
        return False
    allowed = RESTRICTED_SERVICES.get(getattr(obj, "slug", ""))
    return allowed is not None and user.get_username() not in allowed


def slug_is_reserved_for_others(slug, user):
    """True si `slug` est un service réservé auquel `user` n'a pas droit."""
    allowed = RESTRICTED_SERVICES.get(slug or "")
    return allowed is not None and user.get_username() not in allowed


# --------------------------------------------------------------------------- mode maintenance
# Comptes qui peuvent couper tout le site (page unique « site indisponible ») et le rallumer.
# Pendant la maintenance, eux seuls gardent l'accès au site et à la gestion.
MAINTENANCE_ADMINS = {"bfn3774"}


def can_control_maintenance(user):
    return bool(user and user.is_authenticated and user.is_staff and user.get_username() in MAINTENANCE_ADMINS)
