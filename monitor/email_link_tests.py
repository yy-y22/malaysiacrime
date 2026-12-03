from django.conf import settings
from django.core import mail
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.test import TestCase

from monitor.email_urls import email_base_url


class EmailLinkTestCase(TestCase):
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def setUp(self):
        original_url = settings.APP_BASE_URL
        self.addCleanup(setattr, settings, 'APP_BASE_URL', original_url)
        settings.APP_BASE_URL = 'https://crime.example.edu/app/'

    def test_confirmation_links_use_configured_address(self):
        response = self.client.post('/monitor/subscribe/', {
            'email': 'new@example.com', 'lat': 4, 'lng': 102,
            'top': 5, 'bottom': 3, 'left': 101, 'right': 103, 'zoom': 9,
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('https://crime.example.edu/app/monitor/info/', mail.outbox[0].body)
        self.assertIn('https://crime.example.edu/app/monitor/unsubscribe/', mail.outbox[0].body)
        self.assertNotIn('malaysiacrime.com', mail.outbox[0].body)

    def test_terminal_alert_links_use_configured_address(self):
        call_command('send_all', 2009, 1, 3, 0, 0, 0)
        self.assertTrue(mail.outbox)
        for message in mail.outbox:
            self.assertIn('https://crime.example.edu/app/crime/', message.body)
            self.assertIn('https://crime.example.edu/app/monitor/info/', message.body)
            self.assertIn('https://crime.example.edu/app/monitor/unsubscribe/', message.body)
            self.assertNotIn('malaysiacrime.com', message.body)
            self.assertNotIn('/app//', message.body)

    def test_invalid_base_address_has_useful_error(self):
        for address in ('example.com', 'ftp://example.com', 'https://example.com?x=1'):
            settings.APP_BASE_URL = address
            self.assertRaises(ImproperlyConfigured, email_base_url)
