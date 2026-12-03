# Which routing APIs used by malaysiacrime still exist in the target Django?
import django
from django.conf import settings
settings.configure(INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth',
                                   'django.contrib.admin', 'django.contrib.sites',
                                   'django.contrib.sitemaps'], SECRET_KEY='x')
django.setup()
print("Python", __import__('sys').version.split()[0], "| Django", django.get_version())
print()
checks = [
    ("urls.py + 4 app urls.py", "from django.conf.urls.defaults import *"),
    ("urls.py + 4 app urls.py", "from django.conf.urls import patterns, url"),
    ("main/urls.py, monitor/urls.py", "from django.views.generic.simple import direct_to_template"),
    ("feeds/urls.py", "from django.contrib.syndication.views import feed"),
    ("urls.py (comments)", "import django.contrib.comments.urls"),
    ("crime, main, monitor views.py", "from django.core.urlresolvers import reverse"),
    ("crime/models.py", "from django.db.models import permalink"),
    ("main/urls.py (sitemap)", "from django.contrib.sitemaps.views import sitemap"),
    ("replacement", "from django.urls import path, re_path, include, reverse"),
    ("replacement", "from django.views.generic import TemplateView"),
]
for where, stmt in checks:
    try:
        exec(stmt)
        result = "OK"
    except Exception as e:
        result = "FAIL  %s: %s" % (type(e).__name__, str(e).split(" (")[0])
    print("%-32s %-62s %s" % (where, stmt, result))
