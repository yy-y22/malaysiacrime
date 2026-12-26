from datetime import date
from importlib import import_module

from django.apps import apps
from django.test import TestCase

from crime.models import Crime


class SlugTestCase(TestCase):
    """
    Every report must get a working, unique address, whatever its headline is.
    """
    def _inputs(self, headline):
        return {
            'headline': headline, 'date': date(2026, 12, 1), 'location': 'Ipoh',
            'icon': 'G_DEFAULT_ICON', 'lat': 4.6, 'lng': 101.1, 'zoom': 13,
            'details': 'Test report.', 'author': 'Tester',
            'password': '123456', 'password2': '123456',
        }

    def _create(self, headline):
        response = self.client.post('/crime/create/', self._inputs(headline))
        self.assertEqual(response.status_code, 302)
        return Crime.objects.get(headline=headline)

    def test_chinese_headline_does_not_break_any_page(self):
        crime = self._create('抢劫案')
        for path in [crime.get_absolute_url(), '/', '/recent/updated/', '/search/?q=Ipoh',
                     '/feeds/latest.xml', '/feeds/updated.xml', '/sitemap.xml']:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_two_chinese_headlines_get_different_addresses(self):
        self.assertNotEqual(self._create('抢劫案').slug, self._create('盗窃案').slug)

    def test_headlines_with_the_same_slug_can_both_be_saved(self):
        self.assertEqual(self._create('Car theft').slug, 'car-theft')
        self.assertEqual(self._create('Car theft!').slug, 'car-theft-2')

    def test_long_headlines_stay_inside_the_slug_limit(self):
        self._create('a' * 99 + '!')
        crime = self._create('a' * 99 + '?')
        self.assertLessEqual(len(crime.slug), 100)

    def test_address_stays_the_same_after_an_edit(self):
        first = self._create('Car theft')
        second = self._create('Car theft!')
        first.delete()
        second.details = 'Edited.'
        second.save()
        self.assertEqual(second.slug, 'car-theft-2')

    def test_migration_repairs_reports_with_an_empty_slug(self):
        crime = self._create('Car theft')
        Crime.objects.filter(pk=crime.pk).update(slug='')
        import_module('crime.migrations.0002_fill_empty_slugs').fill_empty_slugs(apps, None)
        crime.refresh_from_db()
        self.assertEqual(self.client.get(crime.get_absolute_url()).status_code, 200)
