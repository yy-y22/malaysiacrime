from django.db import migrations


def fill_empty_slugs(apps, schema_editor):
    """Reports saved with an empty slug have no address and break every list they are in."""
    Crime = apps.get_model('crime', 'Crime')
    for crime in Crime.objects.filter(slug=''):
        slug = f'report-id-{crime.pk}'
        while Crime.objects.filter(slug=slug).exists():
            slug += '-x'
        Crime.objects.filter(pk=crime.pk).update(slug=slug)


class Migration(migrations.Migration):

    dependencies = [
        ('crime', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(fill_empty_slugs, migrations.RunPython.noop),
    ]
