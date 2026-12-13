from datetime import date

from django.conf import settings
from django.test import TestCase, override_settings

from crime.models import Crime
from crime.passwords import check_report_password


@override_settings(
    ROOT_URLCONF='crime.urls',
    TEMPLATES=[{**settings.TEMPLATES[0], 'DIRS': []}],
)
class UpdateTestCase(TestCase):
    """
    Test updating a crime report.
    """
    fixtures = ['crime/fixtures/crimes']

    def test_get_update(self):
        """
        Test accessing update page.
        """
        response = self.client.get('/update/1/')
        self.assertTemplateUsed(response, 'crime/update.html')

        self.assertEqual(response.context['crime'].id, 1)
        self.assertEqual(response.context['crime'].headline, "Terrible Crime")

    def test_post_update(self):
        """
        Test post update page.
        """
        inputs = {
            'headline': "Terrible Crime Updated",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "G_DEFAULT_ICON",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "123456",
        }
        response = self.client.post('/update/1/', inputs)
        self.assertRedirects(response, '/title/terrible-crime-updated/')

        crime = Crime.objects.get(pk=1)
        self.assertEqual(crime.headline, inputs['headline'])
        self.assertTrue(check_report_password(inputs['password'], crime.password))

    def test_post_update_password_unmatch(self):
        """
        Test post update with unmatch password.
        """
        inputs = {
            'headline': "Terrible Crime Updated",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "G_DEFAULT_ICON",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "aaaaaa",
        }
        response = self.client.post('/update/1/', inputs)
        self.assertTemplateUsed(response, 'crime/update.html')
        self.assertFormError(
            response.context['form'], 'password', "The password is incorrect."
        )

    def test_post_update_icon_invalid(self):
        """
        Test post update with invalid icon.
        """
        inputs = {
            'headline': "Terrible Crime Updated",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "XXX",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "aaaaaa",
        }
        response = self.client.post('/update/1/', inputs)
        self.assertTemplateUsed(response, 'crime/update.html')
        self.assertFormError(response.context['form'], 'icon', "Invalid icon.")

    def tearDown(self):
        pass
