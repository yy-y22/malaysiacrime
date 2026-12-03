from django.conf import settings
from django.core import mail
from django.db import IntegrityError, transaction
from django.test import TestCase

from monitor import views
from monitor.forms import SubscribeForm
from monitor.models import Moniton


class SubscriptionValidationTestCase(TestCase):
    def setUp(self):
        self.inputs = {
            'email': 'subscriber@example.com', 'lat': 4, 'lng': 102,
            'top': 5, 'bottom': 3, 'left': 101, 'right': 103, 'zoom': 9,
        }

    def test_repeat_subscription_saves_once_and_sends_once(self):
        self.assertEqual(self.client.post('/monitor/subscribe/', self.inputs).status_code, 302)
        original_uuid = Moniton.objects.get().uuid
        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertContains(response, 'already subscribed to this area', count=1)
        self.assertNotContains(response, 'Moniton with this')
        self.assertEqual(Moniton.objects.count(), 1)
        self.assertEqual(Moniton.objects.get().uuid, original_uuid)
        self.assertEqual(len(mail.outbox), 1)

    def test_same_area_with_different_map_view_is_still_duplicate(self):
        self.client.post('/monitor/subscribe/', self.inputs)
        self.inputs.update(lat=4.1, lng=102.1, zoom=10)
        self.assertContains(self.client.post('/monitor/subscribe/', self.inputs), 'already subscribed')
        self.assertEqual(Moniton.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_different_area_and_different_email_are_allowed(self):
        self.client.post('/monitor/subscribe/', self.inputs)
        self.inputs['right'] = 104
        self.assertEqual(self.client.post('/monitor/subscribe/', self.inputs).status_code, 302)
        self.inputs['email'] = 'another@example.com'
        self.assertEqual(self.client.post('/monitor/subscribe/', self.inputs).status_code, 302)
        self.assertEqual(Moniton.objects.count(), 3)

    def test_invalid_rectangles_show_clear_errors_without_saving(self):
        for changes, message in (
                ({'bottom': 6}, 'south boundary'),
                ({'top': 3}, 'south boundary'),
                ({'left': 104}, 'west boundary'),
                ({'right': 101}, 'west boundary'),
                ({'top': 91}, 'valid latitude'),
                ({'left': -181}, 'valid latitude'),
                ({'lat': 'nan'}, 'valid latitude'),
                ({'right': 'inf'}, 'valid latitude')):
            inputs = dict(self.inputs, **changes)
            response = self.client.post('/monitor/subscribe/', inputs)
            self.assertContains(response, message)
        self.assertEqual(Moniton.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_missing_hidden_value_is_visible(self):
        del self.inputs['top']
        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertContains(response, 'This field is required.')
        self.assertEqual(Moniton.objects.count(), 0)

    def test_app_local_template_also_shows_validation_errors(self):
        original_dirs = settings.TEMPLATE_DIRS
        self.addCleanup(setattr, settings, 'TEMPLATE_DIRS', original_dirs)
        settings.TEMPLATE_DIRS = ()
        self.inputs['bottom'] = 6
        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertContains(response, 'south boundary')
        self.assertEqual(Moniton.objects.count(), 0)

    def test_valid_negative_coordinates_are_allowed(self):
        self.inputs.update(lat=-4, lng=-102, top=-3, bottom=-5, left=-103, right=-101)
        self.assertEqual(self.client.post('/monitor/subscribe/', self.inputs).status_code, 302)
        self.assertEqual(Moniton.objects.count(), 1)

    def test_database_rejects_duplicate_even_without_form_validation(self):
        form = SubscribeForm(self.inputs)
        self.assertTrue(form.is_valid())
        form.save()
        with self.assertRaises(IntegrityError):
            with transaction.commit_on_success():
                Moniton.objects.create(**self.inputs)
        self.assertEqual(Moniton.objects.count(), 1)

    def test_concurrent_duplicate_shows_warning_without_another_email(self):
        self.client.post('/monitor/subscribe/', self.inputs)
        original_clean = SubscribeForm.clean
        original_validate_unique = SubscribeForm.validate_unique
        self.addCleanup(setattr, SubscribeForm, 'clean', original_clean)
        self.addCleanup(setattr, SubscribeForm, 'validate_unique', original_validate_unique)
        # Simulate validation completing just before another request inserts.
        SubscribeForm.clean = lambda form: form.cleaned_data
        SubscribeForm.validate_unique = lambda form: None
        response = self.client.post('/monitor/subscribe/', self.inputs)
        self.assertContains(response, 'already subscribed')
        self.assertEqual(Moniton.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_unrelated_insert_error_is_not_reported_as_a_duplicate(self):
        original_save = views.save_subscription
        self.addCleanup(setattr, views, 'save_subscription', original_save)
        def fail(form):
            raise IntegrityError('Unrelated database error')
        views.save_subscription = fail
        self.assertRaises(IntegrityError, self.client.post, '/monitor/subscribe/', self.inputs)
        self.assertEqual(Moniton.objects.count(), 0)
        self.assertFalse(any(self.inputs['email'] in message.to for message in mail.outbox))
