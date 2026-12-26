import sqlite3
from contextlib import closing
from datetime import date, datetime
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import path
from django_comments.models import Comment, CommentFlag

from crime.models import Crime, recently_commented
from crime.passwords import check_report_password, make_report_password
from monitor.models import Moniton


urlpatterns = [
    path("crime/title/<slug:slug>/", lambda request, slug: HttpResponse(), name="crime-title"),
]


class LegacyImportTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "legacy copy.db"
        self.existing_hash = make_report_password("preserved")
        with closing(sqlite3.connect(self.source)) as legacy, legacy:
            legacy.executescript("""
                CREATE TABLE crime_crime (
                    id INTEGER PRIMARY KEY, headline TEXT, slug TEXT, date TEXT, location TEXT,
                    icon TEXT, lat REAL, lng REAL, zoom INTEGER, details TEXT, author TEXT,
                    remote_address TEXT, password TEXT, is_removed INTEGER, created_at TEXT, updated_at TEXT
                );
                INSERT INTO crime_crime VALUES (
                    42, 'Legacy Headline', 'existing-public-slug', '2010-02-01', 'Ipoh',
                    'G_DEFAULT_ICON', 4.59, 101.09, 13, 'Details', 'Reporter', '192.0.2.10',
                    'old-secret', 0, '2010-02-02 12:00:00', '2010-02-03 12:00:00'
                );
                CREATE TABLE monitor_moniton (
                    id INTEGER PRIMARY KEY, email TEXT, lat REAL, lng REAL, top REAL, right REAL,
                    bottom REAL, left REAL, zoom INTEGER, uuid TEXT, created_at TEXT, updated_at TEXT
                );
                INSERT INTO monitor_moniton VALUES (
                    43, 'monitor@example.test', 4.6, 101.1, 4.8, 101.3, 4.4, 100.9, 12,
                    'fixed-token', '2010-02-02 12:00:00', '2010-02-03 12:00:00'
                );
                CREATE TABLE auth_user (id INTEGER PRIMARY KEY, username TEXT);
                INSERT INTO auth_user VALUES (77, 'member');
                CREATE TABLE django_content_type (id INTEGER PRIMARY KEY, app_label TEXT, model TEXT);
                INSERT INTO django_content_type VALUES (78, 'crime', 'crime');
                CREATE TABLE django_site (id INTEGER PRIMARY KEY, domain TEXT, name TEXT);
                INSERT INTO django_site VALUES (79, 'legacy.example.test', 'Legacy site');
                CREATE TABLE django_comments (
                    id INTEGER PRIMARY KEY, content_type_id INTEGER, object_pk TEXT, site_id INTEGER,
                    user_id INTEGER, user_name TEXT, user_email TEXT, user_url TEXT, comment TEXT,
                    submit_date TEXT, ip_address TEXT, is_public INTEGER, is_removed INTEGER
                );
                INSERT INTO django_comments VALUES (
                    44, 78, '42', 79, 77, 'Member', 'member@example.test', '', 'A comment',
                    '2010-02-03 01:00:00', '192.0.2.11', 1, 0
                );
                CREATE TABLE django_comment_flags (
                    id INTEGER PRIMARY KEY, user_id INTEGER, comment_id INTEGER, flag TEXT, flag_date TEXT
                );
                INSERT INTO django_comment_flags VALUES (45, 77, 44, 'suggest removal', '2010-02-04 01:00:00');
            """)
            legacy.execute("""
                INSERT INTO crime_crime SELECT 46, 'Another report', '', date, location,
                    icon, lat, lng, zoom, details, author, remote_address, ?, 1, created_at, updated_at
                FROM crime_crime WHERE id = 42
            """, (self.existing_hash,))

    def test_import_preserves_references_credentials_and_timestamps(self):
        user = get_user_model().objects.create(username="member")
        before = self.source.read_bytes()
        summary = StringIO()
        call_command("import_legacy_data", str(self.source), stdout=summary)

        crime = Crime.objects.get(pk=42)
        self.assertEqual(crime.slug, "existing-public-slug")
        self.assertEqual(crime.created_at, datetime(2010, 2, 2, 12))
        self.assertEqual(crime.updated_at, datetime(2010, 2, 3, 12))
        self.assertEqual(crime.remote_address, "192.0.2.10")
        self.assertTrue(check_report_password("old-secret", crime.password))
        self.assertEqual(Crime.objects.get(pk=46).password, self.existing_hash)
        self.assertTrue(Crime.objects.get(pk=46).is_removed)
        self.assertEqual(Crime.objects.get(pk=46).slug, "report-id-46")
        self.assertEqual(Moniton.objects.get(pk=43).uuid, "fixed-token")
        comment = Comment.objects.get(pk=44)
        self.assertEqual(comment.content_object, crime)
        self.assertEqual(comment.user_id, user.pk)
        self.assertEqual(comment.site.domain, "legacy.example.test")
        self.assertEqual(CommentFlag.objects.get(pk=45).comment_id, comment.pk)
        self.assertEqual(CommentFlag.objects.get(pk=45).user_id, user.pk)
        self.assertEqual(recently_commented(10, 3), [crime])
        self.assertEqual(self.source.read_bytes(), before)
        self.assertIn("Imported 2 reports, 1 subscriptions, 1 comments and 1 flags.", summary.getvalue())

        with self.assertRaisesRegex(CommandError, "already contains domain data"):
            call_command("import_legacy_data", str(self.source))
        self.assertEqual(Crime.objects.count(), 2)

    def test_import_avoids_an_address_that_is_already_used(self):
        get_user_model().objects.create(username="member")
        with closing(sqlite3.connect(self.source)) as legacy, legacy:
            legacy.execute("UPDATE crime_crime SET slug = 'report-id-46' WHERE id = 42")
        call_command("import_legacy_data", str(self.source), stdout=StringIO())
        self.assertEqual(Crime.objects.get(pk=42).slug, "report-id-46")
        self.assertEqual(Crime.objects.get(pk=46).slug, "report-id-46-x")

    def test_missing_destination_user_rolls_back_partial_import(self):
        with self.assertRaisesRegex(CommandError, "Missing destination user"):
            call_command("import_legacy_data", str(self.source))
        self.assertFalse(Crime.objects.exists())
        self.assertFalse(Moniton.objects.exists())
        self.assertFalse(Comment.objects.exists())


@override_settings(ROOT_URLCONF=__name__)
class ModernModelTests(TestCase):
    def test_seed_comments_link_to_reports_under_modern_django(self):
        call_command(
            "loaddata", "main/fixtures/crimes.json", "main/fixtures/comments.json",
            verbosity=0,
        )
        linked_report_ids = [comment.content_object.pk for comment in Comment.objects.order_by("pk")]
        self.assertEqual(linked_report_ids, [1, 2, 2])
        self.assertEqual([crime.pk for crime in recently_commented(10, 3)], [2, 1])

    def test_report_slug_permalink_and_ipv6(self):
        crime = Crime.objects.create(
            headline="A sample report", date=date(2010, 2, 1),
            location="Ipoh", icon="G_DEFAULT_ICON", lat=4.59, lng=101.09,
            zoom=13, author="Reporter", remote_address="2001:db8::1",
        )
        self.assertEqual(str(crime), "A sample report")
        self.assertEqual(crime.get_absolute_url(), "/crime/title/a-sample-report/")
        crime.headline = "Updated report"
        crime.save(update_fields={"headline"})
        crime.refresh_from_db()
        self.assertEqual(crime.slug, "updated-report")
        self.assertEqual(crime.remote_address, "2001:db8::1")
        self.assertEqual(str(Moniton(email="monitor@example.test")), "monitor@example.test")
