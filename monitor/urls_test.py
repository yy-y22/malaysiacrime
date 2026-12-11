"""
URLs for the monitor tests. Monitor pages sit at the root as in the old tests,
and the crime pages are included so crime links in alert emails can be built.
"""
from django.urls import include, path

urlpatterns = [
    path('', include('monitor.urls')),
    path('crime/', include('crime.urls')),
]