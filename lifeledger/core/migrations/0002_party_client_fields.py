from django.db import migrations
from django.db import models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="party",
            name="mobile",
            field=models.CharField(blank=True, max_length=50, verbose_name="Mobile"),
        ),
        migrations.AddField(
            model_name="party",
            name="card_number",
            field=models.CharField(blank=True, max_length=100, verbose_name="Card number"),
        ),
        migrations.AddField(
            model_name="party",
            name="feddans",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=10,
                null=True,
                verbose_name="Feddans",
            ),
        ),
    ]
