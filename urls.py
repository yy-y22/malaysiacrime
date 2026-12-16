from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("", include("main.urls")),
    path("admin/", admin.site.urls),
    path("crime/", include("crime.urls")),
    path("comments/", include("django_comments.urls")),
    path("monitor/", include("monitor.urls")),
    path("feeds/", include("feeds.urls")),
]