from django.core import mail
from django.test import TestCase

from monitor.models import Moniton


class MonitorRequestMethodTestCase(TestCase):
    fixtures = ['monitor/fixtures/monitons.json']

    def test_unsupported_methods_return_405_and_allowed_methods(self):
        cases = (
            ('/monitor/subscribe/', 'GET, POST', ('put', 'delete', 'head', 'options')),
            ('/monitor/unsubscribe/03619ac2453211de8c651fabc0151a16/',
             'GET, POST', ('put', 'delete', 'head', 'options')),
            ('/monitor/info/03619ac2453211de8c651fabc0151a16/',
             'GET', ('post', 'put', 'delete', 'head', 'options')),
        )
        for url, allowed, methods in cases:
            for method in methods:
                response = getattr(self.client, method)(url)
                self.assertEqual(response.status_code, 405, '%s %s' % (method, url))
                self.assertEqual(response['Allow'], allowed)
        self.assertEqual(Moniton.objects.count(), 3)
        self.assertEqual(len(mail.outbox), 0)

    def test_method_is_checked_before_subscription_lookup(self):
        response = self.client.delete('/monitor/unsubscribe/' + '0' * 32 + '/')
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Moniton.objects.count(), 3)

    def test_supported_get_pages_still_render(self):
        for path in ('subscribe/', 'info/03619ac2453211de8c651fabc0151a16/',
                     'unsubscribe/03619ac2453211de8c651fabc0151a16/'):
            self.assertEqual(self.client.get('/monitor/' + path).status_code, 200)
