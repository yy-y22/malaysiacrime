"""
Extra tests for moving the feeds to Django 5.2. The WP6 tests are in tests.py.
"""
from pathlib import Path
from xml.etree import ElementTree

from django.test import TestCase

from crime.models import Crime
from feeds.templatetags.markup import markdown_filter
from feeds.tests import SIMPLE_404_PAGE


class FeedPortTestCase(TestCase):
    fixtures = ['feeds/golden/crimes.json', 'feeds/golden/comments.json']
    maxDiff = None

    def test_feeds_are_the_same_as_the_old_app(self):
        """
        The XML files in feeds/golden were saved from the old Django 1.3 app.
        """
        for name in ['latest', 'updated', 'commented']:
            with self.subTest(feed=name):
                response = self.client.get(f'/feeds/{name}.xml')
                old_xml = Path(f'feeds/golden/{name}.xml').read_text(encoding='utf-8')
                # canonicalize puts both in the same format, e.g. the attribute order.
                self.assertEqual(
                    ElementTree.canonicalize(response.content.decode('utf-8')),
                    ElementTree.canonicalize(old_xml),
                )

    @SIMPLE_404_PAGE
    def test_wrong_addresses_give_404(self):
        """
        The old URL pattern accepted these two by mistake.
        """
        for path in ['/feeds/latestXxml', '/feeds/latest/junk.xml']:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_control_characters_are_removed(self):
        """
        One bad character in a report should not break the feeds.
        """
        Crime.objects.filter(pk=1).update(
            headline='Bad\x0b headline', location='Ipoh\x0c', details='Copied\x0b text',
            author='Re\x1fporter', icon='ICON\x01')

        for name in ['latest', 'updated', 'commented']:
            with self.subTest(feed=name):
                response = self.client.get(f'/feeds/{name}.xml')
                self.assertEqual(response.status_code, 200)
                titles = [title.text for title in ElementTree.fromstring(response.content).iter('title')]
                self.assertIn('Bad headline', titles)


class MarkdownFilterTestCase(TestCase):
    """
    Visitors write the report details, so the filter must remove unsafe things.
    """
    def test_normal_markdown_works(self):
        self.assertEqual(
            markdown_filter('**bold** [link](http://example.org/)'),
            '<p><strong>bold</strong> <a href="http://example.org/">link</a></p>')

    def test_html_is_removed(self):
        for text in ['<script>alert(1)</script>', 'hello <b onclick="alert(1)">you</b>']:
            with self.subTest(text=text):
                html = markdown_filter(text)
                self.assertIn('[HTML_REMOVED]', html)
                self.assertNotIn('<script', html)
                self.assertNotIn('onclick', html)

    def test_unsafe_links_are_emptied(self):
        for url in ['javascript:alert(1)', 'JavaScript:alert(1)', 'javascript&#58;alert(1)',
                    'javascript\\:alert(1)', 'javascript://x/%0aalert(1)', 'data:text/html,x']:
            with self.subTest(url=url):
                self.assertIn('href=""', markdown_filter(f'[click]({url})'))
                self.assertIn('src=""', markdown_filter(f'![image]({url})'))
        self.assertNotIn('javascript', markdown_filter('src="[click](javascript:alert(1))'))

    def test_safe_links_are_kept(self):
        for url in ['http://example.org/a', 'https://en.wikipedia.org/wiki/Help:Contents',
                    'mailto:a@example.org', '/about/']:
            with self.subTest(url=url):
                self.assertIn(f'href="{url}"', markdown_filter(f'[link]({url})'))
