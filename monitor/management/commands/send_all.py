import logging, smtplib
from datetime import datetime, timedelta

from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError
from django.db.models import get_model
from django.template import Context
from django.template.loader import get_template

from crime.models import Crime
from monitor.models import Moniton


class Command(BaseCommand):
    """
    Called by cron job to iterate thru all monitons and send emails accordingly.
    Only check crime reports for the last 24 hours.
    """
    args = '[year month day [hour [minute [second]]]]'
    help = 'Send alerts for the 24 hours ending at the given local date/time (default: now).'

    def handle(self, *args, **options):
        # Get crime reports in the last 24 hours.
        if args:
            try:
                if not 3 <= len(args) <= 6:
                    raise ValueError('Expected year, month, day and optional hour, minute, second.')
                now = datetime(*(int(value) for value in args))
            except (ValueError, TypeError, OverflowError) as error:
                raise CommandError('Invalid alert cutoff: %s. Use year month day [hour minute second].' % error)
        else:
            now = datetime.now()
        try:
            past = now - timedelta(days=1)
        except OverflowError:
            raise CommandError('Invalid alert cutoff: the preceding 24 hours are outside the supported date range.')
        latest_crimes = Crime.objects.filter(is_removed=False, created_at__gt=past, created_at__lte=now)

        # Iterate all monitons. Send emails on crimes that are of interest.
        for m in Moniton.objects.all():
            crimes = [
                x for x in latest_crimes
                if m.bottom <= x.lat <= m.top
                and m.left <= x.lng <= m.right
            ]
            if crimes:
                try:
                    send_mail('[Malaysia Crime] Notification of Crimes',
                        get_template('monitor/notification_email.txt').render(Context({'uuid': m.uuid, 'crimes': crimes})),
                        'noreply@malaysiacrime.com', [m.email])
                except smtplib.SMTPException, e:
                    logging.error(e)
