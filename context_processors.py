from django.conf import settings


def map_settings(request):
    return {"MAPTILER_API_KEY": settings.MAPTILER_API_KEY}
