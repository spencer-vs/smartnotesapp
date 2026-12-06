from django.db import migrations
from decimal import Decimal


def update_package_prices(apps, schema_editor):
    Package = apps.get_model("NoteAppApi", "Package")

    prices = {
        "basic_audio": (4500, "3.50"),
        "basic_youtube": (4500, "3.50"),
        "basic_pro": (9000, "7.00"),

        "medium_audio": (9000, "7.00"),
        "medium_youtube": (9000, "7.00"),
        "medium_pro": (18000, "14.00"),

        "premium_audio": (13500, "10.50"),
        "premium_youtube": (13500, "10.50"),
        "premium_pro": (27000, "21.00"),
    }

    for code, (price_ngn, price_usd) in prices.items():
        Package.objects.filter(code=code).update(
            price_ngn=Decimal(str(price_ngn)),
            price_usd=Decimal(price_usd),
        )


class Migration(migrations.Migration):

    dependencies = [
        ("NoteAppApi", "0033_rename_package_categories"),
    ]

    operations = [
        migrations.RunPython(
            update_package_prices,
            migrations.RunPython.noop,
        ),
    ]
    
    
    


