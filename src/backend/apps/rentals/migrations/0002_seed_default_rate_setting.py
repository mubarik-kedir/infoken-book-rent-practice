"""Seed default RateSetting values from docs/DESIGN.md."""

from decimal import Decimal

from django.db import migrations


def seed_default_rate_setting(apps, schema_editor):
    RateSetting = apps.get_model("rentals", "RateSetting")
    if not RateSetting.objects.exists():
        RateSetting.objects.create(
            daily_rate=Decimal("0.50"),
            late_rate=Decimal("0.50"),
            loan_days=15,
            max_extensions=1,
            max_active=2,
        )


def unseed_default_rate_setting(apps, schema_editor):
    RateSetting = apps.get_model("rentals", "RateSetting")
    RateSetting.objects.filter(
        daily_rate=Decimal("0.50"),
        late_rate=Decimal("0.50"),
        loan_days=15,
        max_extensions=1,
        max_active=2,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("rentals", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_default_rate_setting, unseed_default_rate_setting),
    ]
