"""
Replacement for django.contrib.markup, which Django removed in version 1.6.

It keeps the old names, so templates can still use {% load markup %} and
{{ text|markdown:"safe" }} without changes.
"""
import re
from html import unescape

import markdown
from django import template
from django.utils.safestring import mark_safe
from markdown.extensions import Extension
from markdown.postprocessors import RawHtmlPostprocessor
from markdown.treeprocessors import Treeprocessor
from markdown.util import AMP_SUBSTITUTE


register = template.Library()

SAFE_SCHEMES = {'http', 'https', 'ftp', 'mailto', 'news'}


def is_safe_url(url):
    """Allow relative links and the schemes above, reject the rest (javascript:, data:)."""
    # Look at the link as a browser would: entities decoded, whitespace ignored.
    url = unescape(url.replace(AMP_SUBSTITUTE, '&'))
    url = re.sub(r'[\x00-\x20]', '', url)
    scheme, colon, _ = re.split(r'[/?#]', url, maxsplit=1)[0].partition(':')
    return not colon or scheme.lower() in SAFE_SCHEMES


class RemoveRawHtml(RawHtmlPostprocessor):
    """Show the same placeholder that Markdown 2 showed instead of raw HTML."""

    def stash_to_string(self, text):
        return '[HTML_REMOVED]'


class RemoveUnsafeUrls(Treeprocessor):
    """Empty the address of unsafe links and images."""

    def run(self, root):
        for element in root.iter():
            for attribute in ('href', 'src'):
                if not is_safe_url(element.get(attribute, '')):
                    element.set(attribute, '')


class SafeMode(Extension):
    """The safe_mode option of Markdown 2, which Markdown 3 no longer has."""

    def extendMarkdown(self, md):
        md.postprocessors.register(RemoveRawHtml(md), 'raw_html', 30)
        # Below 0, so it runs after all built-in tree processors.
        md.treeprocessors.register(RemoveUnsafeUrls(md), 'remove_unsafe_urls', -10)


@register.filter(name='markdown', is_safe=True)
def markdown_filter(value, mode='safe'):
    """
    Turn Markdown text written by visitors into HTML.

    Safe mode is always on. The argument is only kept because the templates
    pass it.
    """
    return mark_safe(markdown.markdown(str(value), extensions=[SafeMode()]))
