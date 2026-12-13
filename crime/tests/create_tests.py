from datetime import date

from django.conf import settings
from django.test import Client, TestCase, override_settings

from crime.models import Crime
from crime.passwords import check_report_password


@override_settings(
    ROOT_URLCONF='crime.urls',
    TEMPLATES=[{**settings.TEMPLATES[0], 'DIRS': []}],
)
class CreateTestCase(TestCase):
    """
    Test creating crime report.
    """
    def test_get_create(self):
        """
        Test accessing create page.
        """
        response = self.client.get('/create/')
        self.assertTemplateUsed(response, 'crime/create.html')

    def test_create_view_uses_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)
        response = client.get('/create/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

        response = client.post('/create/', {})
        self.assertEqual(response.status_code, 403)

    def test_post_create(self):
        """
        Test posting to create page.
        """
        inputs = {
            'headline': "Terrible Crime",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "G_DEFAULT_ICON",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "123456",
            'password2': "123456",
        }
        response = self.client.post('/create/', inputs)
        self.assertRedirects(response, '/title/terrible-crime/')

        crime = Crime.objects.latest('created_at')
        self.assertEqual(crime.headline, inputs['headline'])
        self.assertEqual(crime.date, inputs['date'])
        self.assertEqual(crime.location, inputs['location'])
        self.assertEqual(crime.icon, inputs['icon'])
        self.assertAlmostEqual(crime.lat, inputs['lat'])
        self.assertAlmostEqual(crime.lng, inputs['lng'])
        self.assertEqual(crime.details, inputs['details'])
        self.assertEqual(crime.author, inputs['author'])
        self.assertNotEqual(crime.password, inputs['password'])
        self.assertTrue(check_report_password(inputs['password'], crime.password))

    def test_post_create_password_not_match(self):
        """
        Test posting to create with password does not match.
        """
        inputs = {
            'headline': "Terrible Crime",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "G_DEFAULT_ICON",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "123456",
            'password2': "abcdef",
        }
        response = self.client.post('/create/', inputs)
        self.assertTemplateUsed(response, 'crime/create.html')
        self.assertFormError(
            response.context['form'], 'password2', "The passwords do not match."
        )

    def test_post_create_icon_invalid(self):
        """
        Test creating with invalid icon string.
        """
        inputs = {
            'headline': "Terrible Crime",
            'date': date(2009,12,31),
            'location': "Ipoh, Perak",
            'icon': "XXX",
            'lat': 80,
            'lng': 60,
            'zoom': 18,
            'details': "Stealing of power.",
            'author': "Nizar",
            'password': "123456",
            'password2': "abcdef",
        }
        response = self.client.post('/create/', inputs)
        self.assertTemplateUsed(response, 'crime/create.html')
        self.assertFormError(response.context['form'], 'icon', "Invalid icon.")

    def tearDown(self):
        pass
