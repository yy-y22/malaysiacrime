from django.contrib.sitemaps import GenericSitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import path
from django.views.generic import TemplateView

from crime.models import Crime

from . import views


crime_infodict = {'queryset': Crime.objects.filter(is_removed=False).order_by('id'), 'date_field': 'updated_at'}
sitemaps = {'blog': GenericSitemap(crime_infodict)}

urlpatterns = [
    path('', views.index, name='main-index'),
    path('recent/updated/', views.recent_updated, name='main-recent-updated'),
    path('recent/commented/', views.recent_commented, name='main-recent-commented'),
    path('search/', TemplateView.as_view(template_name='main/search.html'), name='main-search'),

    path('icons.js', TemplateView.as_view(template_name='main/icons.js', content_type='application/javascript'), name='main-icons-js'),
    path('robots.txt', TemplateView.as_view(template_name='main/robots.txt', content_type='text/plain')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}),

    path('about/', TemplateView.as_view(template_name='main/about.html'), name='main-about'),
]
