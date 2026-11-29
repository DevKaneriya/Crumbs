from django.db import migrations


def load_seed(apps, schema_editor):
    from kb.seed_data import seed
    seed(apps=apps)


class Migration(migrations.Migration):

    dependencies = [
        ('kb', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(load_seed, migrations.RunPython.noop),
    ]
