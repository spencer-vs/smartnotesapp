from django.db import migrations
from decimal import Decimal


def update_package_catalog(apps, schema_editor):
    Package = apps.get_model("NoteAppApi", "Package")

    # Deactivate the old Medium packages.
    Package.objects.filter(
        code__in=[
            "medium_audio",
            "medium_youtube",
            "medium_pro",
        ]
    ).update(is_active=False)

    # New six-package catalog.
    packages = {
        "basic_audio": {
            "price_ngn": Decimal("4500.00"),
            "price_usd": Decimal("3.50"),
            "audio_credits": 30,
            "youtube_credits": 0,
            "quiz_credits": 30,
            "is_active": True,
        },
        "basic_youtube": {
            "price_ngn": Decimal("4500.00"),
            "price_usd": Decimal("3.50"),
            "audio_credits": 0,
            "youtube_credits": 30,
            "quiz_credits": 30,
            "is_active": True,
        },
        "basic_pro": {
            "price_ngn": Decimal("9000.00"),
            "price_usd": Decimal("7.00"),
            "audio_credits": 30,
            "youtube_credits": 30,
            "quiz_credits": 60,
            "is_active": True,
        },
        "premium_audio": {
            "price_ngn": Decimal("9000.00"),
            "price_usd": Decimal("7.00"),
            "audio_credits": 60,
            "youtube_credits": 0,
            "quiz_credits": 60,
            "is_active": True,
        },
        "premium_youtube": {
            "price_ngn": Decimal("9000.00"),
            "price_usd": Decimal("7.00"),
            "audio_credits": 0,
            "youtube_credits": 60,
            "quiz_credits": 60,
            "is_active": True,
        },
        "premium_pro": {
            "price_ngn": Decimal("18000.00"),
            "price_usd": Decimal("14.00"),
            "audio_credits": 60,
            "youtube_credits": 60,
            "quiz_credits": 120,
            "is_active": True,
        },
    }

    for code, values in packages.items():
        Package.objects.filter(code=code).update(**values)


class Migration(migrations.Migration):

    dependencies = [
        ("NoteAppApi", "0035_packagepurchase_google_play_consumed"),
    ]

    operations = [
        migrations.RunPython(
            update_package_catalog,
            migrations.RunPython.noop,
        ),
    ]