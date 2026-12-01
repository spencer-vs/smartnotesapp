from django.db import migrations


def rename_packages(apps, schema_editor):
    Package = apps.get_model("NoteAppApi", "Package")

    package_updates = {
        "basic_student": ("basic_audio", "basic", "audio"),
        "basic_personal": ("basic_youtube", "basic", "youtube"),
        "basic_scholar": ("basic_pro", "basic", "pro"),

        "medium_student": ("medium_audio", "medium", "audio"),
        "medium_personal": ("medium_youtube", "medium", "youtube"),
        "medium_scholar": ("medium_pro", "medium", "pro"),

        "pro_student": ("premium_audio", "premium", "audio"),
        "pro_personal": ("premium_youtube", "premium", "youtube"),
        "pro_scholar": ("premium_pro", "premium", "pro"),
    }

    for old_code, (new_code, new_level, new_category) in package_updates.items():

        Package.objects.filter(code=old_code).update(
            code=new_code,
            level=new_level,
            category=new_category,
        )


def reverse_rename_packages(apps, schema_editor):
    Package = apps.get_model("NoteAppApi", "Package")

    package_updates = {
        "basic_audio": ("basic_student", "basic", "student"),
        "basic_youtube": ("basic_personal", "basic", "personal"),
        "basic_pro": ("basic_scholar", "basic", "scholar"),

        "medium_audio": ("medium_student", "medium", "student"),
        "medium_youtube": ("medium_personal", "medium", "personal"),
        "medium_pro": ("medium_scholar", "medium", "scholar"),

        "premium_audio": ("pro_student", "pro", "student"),
        "premium_youtube": ("pro_personal", "pro", "personal"),
        "premium_pro": ("pro_scholar", "pro", "scholar"),
    }

    for old_code, (new_code, old_level, old_category) in package_updates.items():

        Package.objects.filter(code=old_code).update(
            code=new_code,
            level=old_level,
            category=old_category,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("NoteAppApi", "0032_alter_package_category_alter_package_level"),
    ]

    operations = [
        migrations.RunPython(
            rename_packages,
            reverse_rename_packages,
        ),
    ]