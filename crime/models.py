import re

from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django_comments import get_model

class Crime(models.Model):
    """
    Represents a crime report.
    """
    headline       = models.CharField(max_length=100, unique=True)
    slug           = models.SlugField(max_length=100, unique=True, db_index=True)
    date           = models.DateField()
    location       = models.CharField(max_length=300)
    icon           = models.CharField(max_length=50)
    lat            = models.FloatField()
    lng            = models.FloatField()
    zoom           = models.IntegerField()
    details        = models.TextField()
    author         = models.CharField(max_length=50)
    remote_address = models.GenericIPAddressField(null=True)
    password       = models.CharField(max_length=128)
    is_removed     = models.BooleanField(default=False)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.slug = self._unique_slug()
        update_fields = kwargs.get('update_fields')
        if update_fields is not None and 'headline' in update_fields:
            kwargs['update_fields'] = set(update_fields) | {'slug'}
        super().save(*args, **kwargs)

    def _unique_slug(self):
        """
        Slug for the headline. Headlines without any Latin letters or numbers (for example
        only Chinese characters) use 'report'. A number is added when the slug is taken.
        """
        # Keep the saved address when the headline did not change, so links do not break.
        if self.slug and Crime.objects.filter(
                pk=self.pk, slug=self.slug, headline=self.headline).exists():
            return self.slug
        base = slugify(self.headline)[:100] or 'report'
        taken = set(
            Crime.objects.exclude(pk=self.pk)
            .filter(slug__startswith=base[:90])
            .values_list('slug', flat=True)
        )
        # Also keep it when the new headline gives the same address.
        if self.slug not in taken and re.fullmatch(re.escape(base) + r'(-\d+)?', self.slug):
            return self.slug
        slug, number = base, 1
        while slug in taken:
            number += 1
            suffix = f'-{number}'
            slug = base[:100 - len(suffix)] + suffix
        return slug

    def __str__(self):
        return self.headline

    def get_absolute_url(self):
        return reverse('crime-title', kwargs={'slug': self.slug})

def recently_commented(comment_window, limit):
    """
    Crimes ordered by their latest comment among the `comment_window` most recent
    comments. Non-numeric, missing and removed crimes are skipped, then the first `limit`
    are returned.
    """
    ids = []
    content_type = ContentType.objects.get_for_model(Crime)
    comments = get_model().objects.filter(content_type=content_type).order_by('-submit_date', '-pk')
    for pk in comments.values_list('object_pk', flat=True)[:comment_window]:
        try:
            pk = int(pk)
        except ValueError:
            continue
        # Ids outside the 64-bit database integer range cannot exist and make in_bulk overflow.
        if abs(pk) < 2 ** 63 and pk not in ids:
            ids.append(pk)
    crimes = Crime.objects.filter(is_removed=False).in_bulk(ids)
    return [crimes[pk] for pk in ids if pk in crimes][:limit]
