from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("website", "0006_administrateurs_principaux")]

    operations = [
        migrations.AddField(
            model_name="sitesettings", name="maintenance_enabled",
            field=models.BooleanField(default=False, verbose_name="site en maintenance"),
        ),
        migrations.AddField(
            model_name="sitesettings", name="maintenance_message_fr",
            field=models.TextField(
                default="Notre site est momentanément indisponible. Nous revenons très bientôt. Merci de votre patience.",
                verbose_name="message de maintenance (français)",
            ),
        ),
        migrations.AddField(
            model_name="sitesettings", name="maintenance_message_en",
            field=models.TextField(
                default="Our website is temporarily unavailable. We will be back very soon. Thank you for your patience.",
                verbose_name="message de maintenance (anglais)",
            ),
        ),
        migrations.AddField(
            model_name="sitesettings", name="maintenance_since",
            field=models.DateTimeField(blank=True, null=True, verbose_name="en maintenance depuis"),
        ),
    ]
