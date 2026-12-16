import re

from django.contrib.gis.feeds import Feed, GeoRSSFeed

from crime.models import Crime, recently_commented


# XML does not allow these characters. They can come from copied text.
CONTROL_CHARACTERS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')


class CrimeRSSFeed(GeoRSSFeed):
    """Remove control characters, because Django 5.2 gives an error for them."""

    def add_item(self, **item):
        for field in ('title', 'description', 'author_name'):
            item[field] = CONTROL_CHARACTERS.sub('', item[field])
        item['categories'] = [CONTROL_CHARACTERS.sub('', c) for c in item['categories']]
        super().add_item(**item)


class CrimeFeed(Feed):
    """The parts that are the same in all three feeds."""
    feed_type = CrimeRSSFeed

    def item_pubdate(self, item):
        return item.updated_at

    def item_author_name(self, item):
        return item.author

    def item_categories(self, item):
        return (item.icon,)

    def item_geometry(self, item):
        return (item.lng, item.lat)


class LatestEntries(CrimeFeed):
    title = "Malaysia Crime Latest Reports"
    link = "/"
    description = "Updates on latest entries in www.malaysiacrime.com."
    title_template = 'feeds/latest_title.html'
    description_template = 'feeds/latest_description.html'

    def items(self):
        return Crime.objects.filter(is_removed=False).order_by('-created_at')[:50]


class CommentedEntries(CrimeFeed):
    title = "Malaysia Crime Recent Commented Reports"
    link = "/recent/commented/"
    description = "Updates on recent commented entries in www.malaysiacrime.com."
    title_template = 'feeds/commented_title.html'
    description_template = 'feeds/commented_description.html'

    def items(self):
        return recently_commented(10, 10)


class UpdatedEntries(CrimeFeed):
    title = "Malaysia Crime Recent Updated Reports"
    link = "/recent/updated/"
    description = "Updates on recent updated entries in www.malaysiacrime.com."
    title_template = 'feeds/updated_title.html'
    description_template = 'feeds/updated_description.html'

    def items(self):
        return Crime.objects.filter(is_removed=False).order_by('-updated_at')[:10]
