"""Copy domain data from a read-only legacy SQLite snapshot."""
import sqlite3
from contextlib import closing
from functools import cache
from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection, transaction
from django_comments.models import Comment, CommentFlag

from crime.models import Crime
from crime.passwords import is_report_password_hash, make_report_password
from monitor.models import Moniton


def rows(source, table):
    return source.execute(f"SELECT * FROM {table} ORDER BY id")


def record(model, row, **overrides):
    # Use the ORM's raw fixture path to retain IDs, slugs and auto timestamps.
    values = {
        field.attname: row[field.attname]
        for field in model._meta.concrete_fields
        if field.attname not in overrides
    }
    model(**values, **overrides).save_base(raw=True, force_insert=True)


class Command(BaseCommand):
    help = "Import reports, subscriptions, comments and comment flags into a fresh modern database."

    def add_arguments(self, parser):
        parser.add_argument("source", type=Path, help="Path to a legacy SQLite snapshot.")

    def handle(self, *args, **options):
        source_path = options["source"].expanduser().resolve()
        if not source_path.is_file():
            raise CommandError("The legacy SQLite source file does not exist.")
        if connection.vendor != "sqlite":
            raise CommandError("This importer requires a SQLite destination.")

        try:
            with connection.cursor() as cursor:
                databases = cursor.execute("PRAGMA database_list").fetchall()
            if any(name == "main" and path and source_path.samefile(path) for _, name, path in databases):
                raise CommandError("Source and destination must be different SQLite files.")

            with closing(sqlite3.connect(source_path.as_uri() + "?mode=ro", uri=True)) as source:
                source.row_factory = sqlite3.Row
                source.execute("BEGIN")
                with transaction.atomic():
                    if any(model.objects.exists() for model in (Crime, Moniton, Comment, CommentFlag)):
                        raise CommandError("The destination already contains domain data. Use a fresh migrated database.")
                    counts = self.import_rows(source)
        except (sqlite3.Error, DatabaseError, IndexError, ValueError) as error:
            # Do not expose row contents, which may include old report passwords.
            raise CommandError(
                f"Import rolled back ({type(error).__name__}). Verify the legacy schema and destination migrations."
            ) from None

        self.stdout.write(self.style.SUCCESS(
            "Imported {} reports, {} subscriptions, {} comments and {} flags.".format(*counts)
        ))

    def import_rows(self, source):
        users = get_user_model()

        @cache
        def user_id(legacy_id):
            if legacy_id is None:
                return None
            old = source.execute(
                "SELECT username FROM auth_user WHERE id = ?", (legacy_id,)
            ).fetchone()
            if old is not None:
                user = users.objects.filter(username=old["username"]).first()
                if user is not None:
                    return user.pk
            raise CommandError(f"Missing destination user for legacy user ID {legacy_id}. Set up that account and retry.")

        @cache
        def content_type_id(legacy_id):
            old = source.execute(
                "SELECT app_label, model FROM django_content_type WHERE id = ?", (legacy_id,)
            ).fetchone()
            if old is not None:
                content_type = ContentType.objects.filter(
                    app_label=old["app_label"], model=old["model"]
                ).first()
                if content_type is not None:
                    return content_type.pk
            raise CommandError(f"No matching content type for legacy ID {legacy_id}.")

        @cache
        def site_id(legacy_id):
            old = source.execute(
                "SELECT domain, name FROM django_site WHERE id = ?", (legacy_id,)
            ).fetchone()
            if old is None:
                raise CommandError(f"No matching site in the legacy database for ID {legacy_id}.")
            site, _ = Site.objects.get_or_create(
                domain=old["domain"], defaults={"name": old["name"]}
            )
            return site.pk

        # The old app saved an empty slug for headlines without Latin letters.
        used_slugs = {row["slug"] for row in rows(source, "crime_crime")}

        report_count = 0
        for row in rows(source, "crime_crime"):
            password = row["password"] or ""
            if not is_report_password_hash(password):
                if len(password) > 20:
                    raise CommandError(f"The edit password format for legacy report {row['id']} is unsupported.")
                password = make_report_password(password)
            remote_address = row["remote_address"] if "remote_address" in row.keys() else None
            slug = row["slug"]
            if not slug:
                slug = f"report-id-{row['id']}"
                while slug in used_slugs:
                    slug += "-x"
            is_removed = bool(row["is_removed"]) if "is_removed" in row.keys() else False
            record(
                Crime, row, password=password, remote_address=remote_address or None,
                is_removed=is_removed,
                slug=slug,
            )
            report_count += 1

        subscription_count = 0
        for row in rows(source, "monitor_moniton"):
            record(Moniton, row)
            subscription_count += 1

        comment_count = 0
        for row in rows(source, "django_comments"):
            record(
                Comment, row, user_id=user_id(row["user_id"]),
                content_type_id=content_type_id(row["content_type_id"]),
                site_id=site_id(row["site_id"]), ip_address=row["ip_address"] or None,
            )
            comment_count += 1

        flag_count = 0
        for row in rows(source, "django_comment_flags"):
            record(CommentFlag, row, user_id=user_id(row["user_id"]))
            flag_count += 1

        # SQLite checks deferred foreign keys on commit. Validate here too so
        # callers running in an outer transaction get the same all-or-nothing result.
        connection.check_constraints()
        return report_count, subscription_count, comment_count, flag_count
