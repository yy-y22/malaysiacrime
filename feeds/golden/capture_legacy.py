"""
Record what the LEGACY app (Python 2.7, Django 1.3.1) serves for reports.json.

The XML files next to this script are its output. feeds/test_equivalence.py
compares the modern feeds with them, so only run this again if reports.json
changes. Run it on `master`, never on `modernise`; see docs/m5-feeds.md.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/')
os.environ['DJANGO_SETTINGS_MODULE'] = 'malaysiacrime.settings_default'
sys.path.insert(0, '/malaysiacrime')

from django.conf import settings
from django.contrib.comments.models import Comment
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.test.client import Client
from django.test.utils import setup_test_environment
from south.management.commands import patch_for_test_db_setup

from crime.models import Crime

setup_test_environment()
patch_for_test_db_setup()
connection.creation.create_test_db(verbosity=0)  # in memory, dev.db is untouched

data = json.load(io.open(os.path.join(HERE, 'reports.json'), encoding='utf-8'))
reports = []
for row in data['reports']:
    report = Crime.objects.create(
        date=row['created_at'][:10], zoom=12, password='x',
        **dict((str(k), v) for k, v in row.items()))
    Crime.objects.filter(pk=report.pk).update(
        created_at=row['created_at'], updated_at=row['updated_at'])
    reports.append(report)
for row in data['comments']:
    Comment.objects.create(
        content_type=ContentType.objects.get_for_model(Crime),
        object_pk=str(reports[row['report']].pk), site_id=settings.SITE_ID,
        user_name='Reader', user_email='reader@example.com',
        comment='A comment', submit_date=row['submit_date'])

for name in ('latest', 'updated', 'commented'):
    response = Client().get('/feeds/%s.xml' % name)
    assert response.status_code == 200, (name, response.status_code)
    with open(os.path.join(HERE, name + '.xml'), 'wb') as output:
        output.write(response.content)
    print('%s.xml: %d bytes, %s' % (name, len(response.content), response['Content-Type']))
