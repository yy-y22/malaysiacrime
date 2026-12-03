import django
import smtplib
import socket
from datetime import datetime

from django.conf import settings
from django.core import mail
from django.core.management import call_command
from django.test import TestCase

from crime.models import Crime
from models import Moniton
from monitor import views


class MonitonTestCase(TestCase):
    """
    Test operations for crime areas monitoring.
    """
    urls = 'monitor.urls'
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def setUp(self):
        # App-local templates match this test's isolated URL configuration.
        original_dirs = settings.TEMPLATE_DIRS
        self.addCleanup(setattr, settings, 'TEMPLATE_DIRS', original_dirs)
        settings.TEMPLATE_DIRS = ()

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
        self.assertEquals(mail.outbox[0].to, [inputs['email']])
        self.assertEquals(mail.outbox[0].subject, 'Malaysia Crime Monitor subscription')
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
        self.assertFormError(response, 'form', 'email', 'Enter a valid e-mail address.')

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
        self.assertEquals(response.context['moniton'].email, 'zul@example.com')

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
        self.assertEquals(response.context['moniton'], Moniton.objects.get(pk=1))

    def test_notification(self):
        """
        Test the correctness of notifications.
        """
        call_command("send_all", 2009, 1, 3, 0, 0, 0) # 2009-01-03 midnight

        self.assertEquals(len(mail.outbox), 3)

        self.assertEquals(mail.outbox[0].to, ['kegan@example.com'])
        self.assertNotEquals(mail.outbox[0].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEquals(mail.outbox[0].body.rfind('Terrible Crime East'), -1)
        self.assertNotEquals(mail.outbox[0].body.rfind('Terrible Crime West'), -1)

        self.assertEquals(mail.outbox[1].to, ['zul@example.com'])
        self.assertNotEquals(mail.outbox[1].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEquals(mail.outbox[1].body.rfind('Terrible Crime East'), -1)

        self.assertEquals(mail.outbox[2].to, ['leremy@example.com'])
        self.assertNotEquals(mail.outbox[2].body.rfind('Terrible Crime Middle In Date'), -1)
        self.assertNotEquals(mail.outbox[2].body.rfind('Terrible Crime West'), -1)

    def test_notification_none(self):
        """
        Test the correctness of notifications with no crimes in last 24 hours.
        """
        call_command("send_all", 2009, 1, 20, 0, 0, 0) # 2009-01-20 midnight
        self.assertFalse(mail.outbox)

    def tearDown(self):
        pass


class SubscriptionEmailFailureTestCase(TestCase):
    """Email failures must not undo a subscription or invite resubmission."""
    urls = 'malaysiacrime.urls'

    def setUp(self):
        self.inputs = {
            'email': 'subscriber@example.com',
            'lat': 4.0, 'lng': 102.0,
            'top': 5.0, 'right': 103.0, 'bottom': 3.0, 'left': 101.0,
            'zoom': 9,
        }
        self.original_send_mail = views.send_mail
        self.addCleanup(setattr, views, 'send_mail', self.original_send_mail)

    def _assert_email_failure(self, error=None, result=0):
        def send_mail(*args, **kwargs):
            if error is not None:
                raise error
            return result
        views.send_mail = send_mail

        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertRedirects(response, '/monitor/subscribe/done/?email_failed=1')
        subscription = Moniton.objects.get(email=self.inputs['email'])
        self.assertEqual(len(subscription.uuid), 32)
        self.assertEqual(subscription.top, self.inputs['top'])
        self.assertEqual(subscription.left, self.inputs['left'])

        # Both the production and app-local template must report the failure.
        original_dirs = settings.TEMPLATE_DIRS
        self.addCleanup(setattr, settings, 'TEMPLATE_DIRS', original_dirs)
        for template_dirs in (original_dirs, ()):
            settings.TEMPLATE_DIRS = template_dirs
            confirmation = self.client.get(response['Location'])
            self.assertContains(confirmation, 'Your subscription has been saved')
            self.assertContains(confirmation, 'could not send the confirmation email')
            self.assertContains(confirmation, 'You do not need to subscribe again')
            self.assertNotContains(confirmation, 'You will receive an email shortly')
        self.assertEqual(Moniton.objects.count(), 1)

    def test_smtp_failure_preserves_subscription(self):
        self._assert_email_failure(error=smtplib.SMTPException('Delivery failed'))

    def test_connection_failure_preserves_subscription(self):
        self._assert_email_failure(error=socket.error('Connection refused'))

    def test_zero_emails_sent_shows_warning(self):
        self._assert_email_failure()

    def test_success_shows_confirmation_without_warning(self):
        response = self.client.post('/monitor/subscribe/', self.inputs, follow=True)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.inputs['email']])
        self.assertEqual(Moniton.objects.count(), 1)
        self.assertContains(response, 'Please check your inbox for a confirmation email')
        self.assertNotContains(response, 'could not send')

    def test_invalid_email_does_not_save_or_send(self):
        self.inputs['email'] = 'invalid'
        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Moniton.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)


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
