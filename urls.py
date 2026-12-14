from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("crime/", include("crime.urls")),
    path("monitor/", include("monitor.urls")),
    path("feeds/", include("feeds.urls")),
]