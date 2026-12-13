from django.urls import path, re_path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("subscribe/", views.subscribe, name="monitor-subscribe"),
    path(
        "subscribe/done/",
        TemplateView.as_view(template_name="monitor/subscribe_done.html"),
        name="monitor-subscribe-done",
    ),
    re_path(
        r"^unsubscribe/(?P<uuid>[\w\d]{32})/$",
        views.unsubscribe,
        name="monitor-unsubscribe",
    ),
    path(
        "unsubscribe/done/",
        TemplateView.as_view(template_name="monitor/unsubscribe_done.html"),
        name="monitor-unsubscribe-done",
    ),
    re_path(
        r"^info/(?P<uuid>[\w\d]{32})/$",
        views.information,
        name="monitor-info",
    ),
]
