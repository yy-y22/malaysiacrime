from urlparse import urlsplit

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def email_base_url():
    """Use one configured public address for web and scheduled-job emails."""
    base_url = settings.APP_BASE_URL.rstrip('/')
    parts = urlsplit(base_url)
    if (parts.scheme not in ('http', 'https') or not parts.netloc
            or parts.query or parts.fragment or parts.username or parts.password):
        raise ImproperlyConfigured('APP_BASE_URL must be an absolute HTTP or HTTPS address.')
    return base_url
