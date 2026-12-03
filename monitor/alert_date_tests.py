from datetime import datetime, timedelta
from StringIO import StringIO

from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from crime.models import Crime
from monitor.management.commands.send_all import Command
from monitor.models import Moniton


class AlertDateTestCase(TestCase):
    fixtures = ['monitor/fixtures/monitons.json', 'monitor/fixtures/crimes.json']

    def setUp(self):
        Moniton.objects.exclude(pk=1).delete()
        Crime.objects.exclude(pk=2).delete()
        self.cutoff = datetime(2009, 1, 3)

    def test_text_arguments_from_terminal_work(self):
        command = Command()
        command.stdout = StringIO()
        command.stderr = StringIO()
        command.run_from_argv(['manage.py', 'send_all', '2009', '1', '3', '0', '0', '0'])
        self.assertEqual(len(mail.outbox), 1)

    def test_date_without_time_uses_midnight(self):
        call_command('send_all', '2009', '1', '3')
        self.assertEqual(len(mail.outbox), 1)

    def test_invalid_dates_raise_useful_command_error_before_sending(self):
        for args in (('1', '1', '1'), ('2009', '2', '30'), ('year', '1', '3'), ('2009', '1'),
                     ('2009', '1', '3', '24'), ('2009', '1', '3', '0', '0', '0', '0')):
            try:
                Command().handle(*args)
            except CommandError as error:
                self.assertIn('Invalid alert cutoff', str(error))
            else:
                self.fail('Invalid date was accepted: %r' % (args,))
        self.assertEqual(len(mail.outbox), 0)

    def test_terminal_invalid_date_exits_with_message(self):
        errors = StringIO()
        with self.assertRaises(SystemExit) as result:
            Command().execute('2009', '2', '30', stderr=errors)
        self.assertEqual(result.exception.code, 1)
        self.assertIn('Invalid alert cutoff', errors.getvalue())
        self.assertEqual(len(mail.outbox), 0)

    def _assert_report_time(self, report_time, expected_messages):
        Crime.objects.filter(pk=2).update(created_at=report_time)
        call_command('send_all', '2009', '1', '3')
        self.assertEqual(len(mail.outbox), expected_messages)

    def test_report_after_cutoff_is_excluded(self):
        self._assert_report_time(self.cutoff + timedelta(seconds=1), 0)

    def test_report_at_cutoff_is_included(self):
        self._assert_report_time(self.cutoff, 1)

    def test_report_just_inside_window_is_included(self):
        self._assert_report_time(self.cutoff - timedelta(days=1) + timedelta(seconds=1), 1)

    def test_report_at_start_is_excluded_to_avoid_adjacent_window_overlap(self):
        self._assert_report_time(self.cutoff - timedelta(days=1), 0)

    def test_report_before_window_is_excluded(self):
        self._assert_report_time(self.cutoff - timedelta(days=1, seconds=1), 0)

    def test_removed_report_is_excluded(self):
        Crime.objects.filter(pk=2).update(is_removed=True)
        call_command('send_all', '2009', '1', '3')
        self.assertEqual(len(mail.outbox), 0)

    def test_default_cutoff_uses_current_time(self):
        Crime.objects.filter(pk=2).update(created_at=datetime.now() - timedelta(hours=1))
        call_command('send_all')
        self.assertEqual(len(mail.outbox), 1)
