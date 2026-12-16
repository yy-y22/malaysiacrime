from django.urls import path

from .feeders import CommentedEntries, LatestEntries, UpdatedEntries


urlpatterns = [
    path('latest.xml', LatestEntries(), name='feeds-latest'),
    path('commented.xml', CommentedEntries(), name='feeds-commented'),
    path('updated.xml', UpdatedEntries(), name='feeds-updated'),
]
