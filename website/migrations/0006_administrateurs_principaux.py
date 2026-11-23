"""Crée le groupe « Administrateurs principaux » et y place le compte Christian s'il existe.
Voir dashboard/permissions.py pour les niveaux de comptes."""

from django.conf import settings
from django.db import migrations

GROUP = "Administrateurs principaux"
FIRST_PRINCIPALS = ["Christian"]


def create_group(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    group, _ = Group.objects.get_or_create(name=GROUP)
    for user in User.objects.filter(username__in=FIRST_PRINCIPALS):
        user.groups.add(group)
        if not user.is_superuser:
            user.is_superuser = True
            user.is_staff = True
            user.save(update_fields=["is_superuser", "is_staff"])


class Migration(migrations.Migration):
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("website", "0005_icones_points_forts"),
    ]

    operations = [migrations.RunPython(create_group, migrations.RunPython.noop)]
