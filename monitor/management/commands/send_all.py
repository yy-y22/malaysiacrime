import logging
from datetime import datetime, timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.template.loader import get_template

from crime.models import Crime
from monitor.models import Moniton


class Command(BaseCommand):
    """
    Called by cron job to iterate thru all monitons and send emails accordingly.
    Only check crime reports for the last 24 hours.
    """
    help = 'Email subscribers about crimes reported inside their area in the last 24 hours.'

    def add_arguments(self, parser):
        # Optional date for testing: year month day hour minute second.
        parser.add_argument('date', nargs='*', type=int)

    def handle(self, *args, **options):
        # Get crime reports in the last 24 hours.
        date = options['date']
        now = datetime(*date) if date else datetime.now()
        past = now - timedelta(1)
        latest_crimes = Crime.objects.filter(is_removed=False, created_at__gt=past)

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
                        get_template('monitor/notification_email.txt').render({
                            'uuid': m.uuid, 'crimes': crimes, 'base_url': settings.APP_BASE_URL}),
                        'noreply@malaysiacrime.com', [m.email])
                except OSError as e:
                    logging.error(e)