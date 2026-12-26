import django
from datetime import datetime
from unittest import mock

from django.conf import settings
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings

from crime.models import Crime
from .models import Moniton


# Use only the app's own simple templates, like the old TEMPLATE_DIRS = () trick.
APP_TEMPLATES_ONLY = [dict(settings.TEMPLATES[0], DIRS=[])]


@override_settings(ROOT_URLCONF='monitor.urls_test', TEMPLATES=APP_TEMPLATES_ONLY)
class MonitonTestCase(TestCase):
    """
    Test operations for crime areas monitoring.
    """
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def test_get_subscribe(self):
        """
        Test accessing subscribe page.
        """
        response = self.client.get('/subscribe/')
        self.assertTemplateUsed(response, 'monitor/subscribe.html')

    def test_post_subscribe(self):
        """
        Test subscribing to monitor.
        """
        inputs = {
            'email': 'kegan@kegan.info',
            'lat': 1.1234,
            'lng': 1.1234,
            'top': 1.1234,
            'right': 1.1234,
            'bottom': 1.1234,
            'left': 1.1234,
            'zoom': 9,
        }
        response = self.client.post('/subscribe/', inputs)

        self.assertTrue(mail.outbox)
        self.assertEqual(mail.outbox[0].to, [inputs['email']])
        self.assertEqual(mail.outbox[0].subject, 'Malaysia Crime Monitor subscription')
        self.assertRedirects(response, '/subscribe/done/')

    def test_post_subscribe_email_invalid(self):
        """
        Test subscribing to monitor.
        """
        inputs = {
            'email': 'xxx',
            'top': 1.1234,
            'right': 1.1234,
            'bottom': 1.1234,
            'left': 1.1234,
            'zoom': 9,
        }
        response = self.client.post('/subscribe/', inputs, follow=True)
        self.assertFormError(response.context['form'], 'email', 'Enter a valid email address.')

    def test_get_unsubscribe_uuid_invalid(self):
        """
        Test getting unsubscription with invalid uuid.
        """
        response = self.client.get('/unsubscribe/%s/' % 'xxx')
        self.assertTemplateUsed(response, '404.html')

    def test_get_unsubscribe(self):
        """
        Test getting an unsubscription.
        """
        response = self.client.get('/unsubscribe/%s/' % '4ad2302c454311de8b3387c74347e6f7')
        self.assertTemplateUsed(response, 'monitor/unsubscribe.html')
        self.assertEqual(response.context['moniton'].email, 'zul@example.com')

    def test_post_unsubscribe_uuid_invalid(self):
        """
        Test unsubscription with invalid uuid.
        """
        response = self.client.post('/unsubscribe/%s/' % 'xxx')
        self.assertTemplateUsed(response, '404.html')

    def test_post_unsubscribe(self):
        """
        Test unsubscription.
        """
        response = self.client.post('/unsubscribe/%s/' % '5432a3fc49ff11de854c1730b0756f01', follow=True)
        self.assertTemplateUsed(response, 'monitor/unsubscribe_done.html')
        self.assertRaises(django.core.exceptions.ObjectDoesNotExist, Moniton.objects.get, email='leremy@example.com')

    def test_get_information(self):
        """
        Test showing the area of subscription.
        """
        response = self.client.get('/info/%s/' % '03619ac2453211de8c651fabc0151a16')
        self.assertTemplateUsed(response, 'monitor/information.html')
        self.assertEqual(response.context['moniton'], Moniton.objects.get(pk=1))

    def test_notification(self):
        """
        Test the correctness of notifications.
        """
        call_command("send_all", 2009, 1, 3, 0, 0, 0) # 2009-01-03 midnight

        self.assertEqual(len(mail.outbox), 3)

        self.assertEqual(mail.outbox[0].to, ['kegan@example.com'])
        self.assertNotEqual(mail.outbox[0].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEqual(mail.outbox[0].body.rfind('Terrible Crime East'), -1)
        self.assertNotEqual(mail.outbox[0].body.rfind('Terrible Crime West'), -1)

        self.assertEqual(mail.outbox[1].to, ['zul@example.com'])
        self.assertNotEqual(mail.outbox[1].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEqual(mail.outbox[1].body.rfind('Terrible Crime East'), -1)

        self.assertEqual(mail.outbox[2].to, ['leremy@example.com'])
        self.assertNotEqual(mail.outbox[2].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEqual(mail.outbox[2].body.rfind('Terrible Crime West'), -1)

    def test_notification_none(self):
        """
        Test the correctness of notifications with no crimes in last 24 hours.
        """
        call_command("send_all", 2009, 1, 20, 0, 0, 0) # 2009-01-20 midnight
        self.assertFalse(mail.outbox)

    def test_post_subscribe_mail_server_down(self):
        """
        Test that subscribing still works when the mail server cannot be reached.
        """
        inputs = {
            'email': 'kegan@kegan.info',
            'lat': 1.1234,
            'lng': 1.1234,
            'top': 1.1234,
            'right': 1.1234,
            'bottom': 1.1234,
            'left': 1.1234,
            'zoom': 9,
        }
        with mock.patch('monitor.views.send_mail', side_effect=ConnectionRefusedError):
            response = self.client.post('/subscribe/', inputs)

        self.assertRedirects(response, '/subscribe/done/')
        self.assertTrue(Moniton.objects.filter(email='kegan@kegan.info').exists())

    def test_notification_mail_server_down(self):
        """
        Test that send_all logs the error instead of crashing when the mail server cannot be reached.
        """
        with mock.patch('monitor.management.commands.send_all.send_mail', side_effect=ConnectionRefusedError):
            with self.assertLogs(level='ERROR'):
                call_command("send_all", 2009, 1, 3, 0, 0, 0)

    def tearDown(self):
        pass
    

class AreaNotificationTestCase(TestCase):
    """Send alerts only for reports inside or on the subscribed rectangle."""
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def setUp(self):
        # Keep one subscriber and one report from the last 24 hours.
        Moniton.objects.exclude(pk=1).delete()
        Moniton.objects.filter(pk=1).update(
            lat=4.0, lng=102.0,
            top=5.0, bottom=3.0, left=100.0, right=105.0,
        )
        Crime.objects.exclude(pk=2).delete()

    def _notify_at(self, lat, lng):
        Crime.objects.filter(pk=2).update(lat=lat, lng=lng)
        call_command('send_all', 2009, 1, 3, 0, 0, 0)

    def test_report_inside_area_sends_notification(self):
        self._notify_at(4.0, 102.0)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['kegan@example.com'])
        self.assertIn('Terrible Crime Middle In Date', mail.outbox[0].body)

    def test_report_south_of_area_sends_no_notification(self):
        self._notify_at(2.9, 102.0)
        self.assertEqual(len(mail.outbox), 0)

    def test_report_north_of_area_sends_no_notification(self):
        self._notify_at(5.1, 102.0)
        self.assertEqual(len(mail.outbox), 0)

    def test_report_west_of_area_sends_no_notification(self):
        self._notify_at(4.0, 99.9)
        self.assertEqual(len(mail.outbox), 0)

    def test_report_east_of_area_sends_no_notification(self):
        self._notify_at(4.0, 105.1)
        self.assertEqual(len(mail.outbox), 0)

    def test_report_on_south_boundary_sends_notification(self):
        self._notify_at(3.0, 102.0)
        self.assertEqual(len(mail.outbox), 1)

    def test_report_on_north_boundary_sends_notification(self):
        self._notify_at(5.0, 102.0)
        self.assertEqual(len(mail.outbox), 1)

    def test_report_on_west_boundary_sends_notification(self):
        self._notify_at(4.0, 100.0)
        self.assertEqual(len(mail.outbox), 1)

    def test_report_on_east_boundary_sends_notification(self):
        self._notify_at(4.0, 105.0)
        self.assertEqual(len(mail.outbox), 1)

    def test_area_with_negative_longitudes_sends_notification(self):
        Moniton.objects.filter(pk=1).update(
            lng=-102.0, left=-105.0, right=-100.0,
        )
        self._notify_at(4.0, -102.0)
        self.assertEqual(len(mail.outbox), 1)


@override_settings(APP_BASE_URL='https://crime.example.edu')
class EmailLinkTestCase(TestCase):
    """Links in emails must open the site that sent them, not the old domain."""
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def _check(self, body, *paths):
        self.assertNotIn('malaysiacrime.com', body)
        for path in paths:
            self.assertIn('https://crime.example.edu' + path, body)

    def test_confirmation_email_links(self):
        self.client.post('/monitor/subscribe/', {
            'email': 'new@example.com', 'lat': 4, 'lng': 102,
            'top': 5, 'bottom': 3, 'left': 101, 'right': 103, 'zoom': 9,
        })
        self._check(mail.outbox[0].body, '/monitor/info/', '/monitor/unsubscribe/')

    def test_alert_email_links(self):
        call_command('send_all', 2009, 1, 3, 0, 0, 0)
        self.assertTrue(mail.outbox)
        for message in mail.outbox:
            self._check(message.body, '/crime/title/', '/monitor/info/', '/monitor/unsubscribe/')

    def test_alert_email_shows_special_characters(self):
        Crime.objects.filter(pk=2).update(headline='Theft & "fraud"', location="Jalan O'Neil")
        call_command('send_all', 2009, 1, 3, 0, 0, 0)
        self.assertIn('Theft & "fraud"', mail.outbox[0].body)
        self.assertIn("Jalan O'Neil", mail.outbox[0].body)
