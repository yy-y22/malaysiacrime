from django.test import TestCase, override_settings
from django.urls import reverse


class AddressSearchUITestCase(TestCase):
    fixtures = ['crime/fixtures/crimes']

    @override_settings(MAPTILER_API_KEY='test-map-key')
    def test_create_page_has_configured_address_search(self):
        response = self.client.get(reverse('crime-create'))

        self.assertContains(response, 'id="location-search-button"')
        self.assertContains(response, 'id="location-search-status"')
        self.assertContains(response, 'https://api.maptiler.com/geocoding/')
        self.assertContains(response, 'test\\u002Dmap\\u002Dkey')

    @override_settings(MAPTILER_API_KEY='test-map-key')
    def test_update_page_has_configured_address_search(self):
        response = self.client.get(reverse('crime-update', args=[1]))

        self.assertContains(response, 'id="location-search-button"')
        self.assertContains(response, 'id="location-search-status"')
        self.assertContains(response, 'https://api.maptiler.com/geocoding/')
        self.assertContains(response, 'test\\u002Dmap\\u002Dkey')
