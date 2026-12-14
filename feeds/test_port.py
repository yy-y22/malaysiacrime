"""
Tests for the port from Django 1.3 to Django 5.2.

feeds/tests.py is the WP6 suite and runs on both versions. This file covers what
that suite does not check: that the XML is the same as the legacy XML, that
unsafe text is still removed, and the few places where we changed behaviour.
"""
import json
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.template import Context, Template
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django_comments.models import Comment

from crime.models import Crime
from feeds.tests import SIMPLE_404_PAGE


GOLDEN = Path(__file__).resolve().parent / 'golden'
FEEDS = ('latest', 'updated', 'commented')


def create_report(**fields):
    """Create a report and keep the given timestamps, which save() would replace."""
    timestamps = {name: datetime.fromisoformat(fields.pop(name, '2009-01-01 00:00:00'))
                  for name in ('created_at', 'updated_at')}
    values = {
        'headline': 'Report', 'location': 'Ipoh', 'icon': 'G_DEFAULT_ICON',
        'lat': 4.6, 'lng': 101.1, 'zoom': 12, 'details': 'Details',
        'author': 'Reporter', 'password': 'x', **fields,
    }
    report = Crime.objects.create(date=timestamps['created_at'].date(), **values)
    Crime.objects.filter(pk=report.pk).update(**timestamps)
    return report


def create_comment(report, submit_date):
    return Comment.objects.create(
        content_type=ContentType.objects.get_for_model(Crime),
        object_pk=str(report.pk), site_id=settings.SITE_ID,
        user_name='Reader', user_email='reader@example.com', comment='A comment',
        submit_date=datetime.fromisoformat(submit_date),
    )


class LegacyEquivalenceTests(TestCase):
    """
    The golden XML files were recorded from the Django 1.3.1 app with the same
    reports and comments. The new feeds must produce the same documents.
    """
    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        data = json.loads((GOLDEN / 'reports.json').read_text(encoding='utf-8'))
        reports = [create_report(**row) for row in data['reports']]
        for row in data['comments']:
            create_comment(reports[row['report']], row['submit_date'])

    def test_feeds_match_the_legacy_xml(self):
        for name in FEEDS:
            with self.subTest(feed=name):
                response = self.client.get(f'/feeds/{name}.xml')
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response['Content-Type'].startswith('application/rss+xml'))
                # Canonical form ignores only syntax, such as attribute order.
                self.assertEqual(
                    ElementTree.canonicalize(response.content.decode('utf-8')),
                    ElementTree.canonicalize(from_file=GOLDEN / f'{name}.xml'),
                )


class FeedUrlTests(TestCase):
    def test_each_feed_has_its_own_url_name(self):
        for name in FEEDS:
            self.assertEqual(reverse(f'feeds-{name}'), f'/feeds/{name}.xml')

    @SIMPLE_404_PAGE
    def test_only_the_exact_addresses_work(self):
        # The old pattern had an unescaped dot and accepted the first two.
        for path in ('latestXxml', 'latest/junk.xml', 'latest.xml/', '.xml', ''):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(f'/feeds/{path}').status_code, 404)


class ControlCharacterTests(TestCase):
    def test_control_characters_do_not_break_the_feeds(self):
        report = create_report(headline='Pasted\x0b headline', location='Ipoh\x0c',
                               details='from\x0bWord', author='Re\x1fporter', icon='ICON\x01')
        create_comment(report, '2009-01-02 00:00:00')
        for name in FEEDS:
            with self.subTest(feed=name):
                response = self.client.get(f'/feeds/{name}.xml')
                self.assertEqual(response.status_code, 200)
                item = ElementTree.fromstring(response.content).find('channel/item')
                self.assertEqual(item.find('title').text, 'Pasted headline')
                self.assertEqual(item.find('category').text, 'ICON')


class SafeMarkdownTests(SimpleTestCase):
    def render(self, text):
        template = Template('{% load markup %}{{ text|markdown:"safe" }}')
        return template.render(Context({'text': text}))

    def test_normal_markdown_is_unchanged(self):
        self.assertHTMLEqual(
            self.render('**bold** [link](http://example.org/?a=1&b=2)'),
            '<p><strong>bold</strong> <a href="http://example.org/?a=1&amp;b=2">link</a></p>')

    def test_raw_html_is_removed(self):
        for text in ('<script>alert(1)</script>', 'x <b onclick="alert(1)">y</b>',
                     '<div onclick="alert(1)">x</div>', '<!-- comment -->',
                     '<a href="javascript:alert(1)">x</a>'):
            with self.subTest(text=text):
                html = self.render(text)
                self.assertIn('[HTML_REMOVED]', html)
                for unsafe in ('<script', 'onclick', 'javascript:', '<!--'):
                    self.assertNotIn(unsafe, html)

    def test_unsafe_link_addresses_are_emptied(self):
        for url in ('javascript:alert(1)', 'JavaScript:alert(1)', 'java\tscript:alert(1)',
                    'vbscript:x', 'data:text/html;base64,AAA',
                    # Markdown 3 keeps the entity, so a browser would read it as a colon.
                    'javascript&#58;alert(1)',
                    # The legacy filter let this one through.
                    'javascript://x/%0aalert(1)'):
            with self.subTest(url=url):
                self.assertIn('href=""', self.render(f'[x]({url})'))
                self.assertIn('src=""', self.render(f'![x]({url})'))
        self.assertIn('href=""', self.render('[x][1]\n\n[1]: javascript:alert(1)'))

    def test_safe_link_addresses_are_kept(self):
        for url in ('http://example.org/a', 'https://example.org:8080/a', '/about/',
                    'page.html#top', 'mailto:a@example.org', '//example.org/a',
                    'https://en.wikipedia.org/wiki/Help:Contents'):
            with self.subTest(url=url):
                self.assertIn(f'href="{url}"', self.render(f'[x]({url})'))

    def test_email_autolink_still_works(self):
        self.assertIn('href="&#109;', self.render('<reader@example.com>'))
