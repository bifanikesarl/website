from django import template
from django.utils.html import format_html

register = template.Library()

# Icônes Flaticon UIcons (Regular Rounded), déclarées dans static/css/icons.css.
# Ajouter une icône : ajouter sa règle « .fi-<nom>:before » dans icons.css puis son nom ici.
ICONS = {
    "arrow": "arrow-small-right",
    "menu": "menu-burger",
    "close": "cross-small",
    "check": "check",
    "briefcase": "briefcase",
    "layers": "layers",
    "shield": "shield-check",
    "users": "users",
    "search": "search",
    "sun": "sun",
    "moon": "moon",
    "pause": "pause",
    "play": "play",
    "home": "home",
    "handshake": "handshake",
    "target": "bullseye-arrow",
    "image": "picture",
    "share": "share",
    "file": "document",
    "lock": "lock",
    "mail": "envelope",
    "settings": "settings",
    "text": "text",
    "logout": "sign-out-alt",
    "external": "arrow-up-right-from-square",
    "eye": "eye",
    "eye-off": "eye-crossed",
    "trash": "trash",
    "plus": "plus",
    "up": "angle-small-up",
    "down": "angle-small-down",
    "edit": "pencil",
    "grid": "apps",
    "download": "download",
    "user": "user",
    # Icônes illustrées (points forts et engagements)
    "method": "clipboard-list-check",
    "integrated": "puzzle-pieces",
    "safety": "hard-hat",
    "client": "customer-care",
    "safety-worker": "user-helmet-safety",
    "skills": "user-skill-gear",
    "trust": "handshake-trust",
    "building": "building",
    "growth": "chart-line-up",
    "network": "people-network-partner",
    "solidarity": "hands-heart",
}


@register.simple_tag
def icon(name, size=20):
    key = name if name in ICONS else "arrow"
    return format_html(
        '<i class="fi fi-{} icon" style="font-size: {}px; width: {}px; height: {}px" aria-hidden="true"></i>',
        key, size, size, size,
    )
