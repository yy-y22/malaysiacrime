"""
The markdown filter from django.contrib.markup, which Django has removed.
"""
from html import unescape

import markdown
from django import template
from django.utils.safestring import mark_safe
from markdown.postprocessors import RawHtmlPostprocessor
from markdown.treeprocessors import Treeprocessor
from markdown.util import AMP_SUBSTITUTE


register = template.Library()

SAFE_LINKS = ('http:', 'https:', 'ftp:', 'mailto:', 'news:')


class RemoveRawHtml(RawHtmlPostprocessor):
    """Put [HTML_REMOVED] where the visitor wrote HTML, like the old Markdown did."""

    def stash_to_string(self, text):
        return '[HTML_REMOVED]'


class RemoveUnsafeLinks(Treeprocessor):
    """Empty links such as javascript:alert(1). Links without a colon are fine."""

    def run(self, root):
        for element in root.iter():
            for name in ('href', 'src'):
                # Markdown hides & as AMP_SUBSTITUTE, and &#58; is also a colon.
                url = unescape(element.get(name, '').replace(AMP_SUBSTITUTE, '&'))
                if ':' in url and not url.lower().startswith(SAFE_LINKS):
                    element.set(name, '')


@register.filter(name='markdown')
def markdown_filter(text, mode='safe'):
    """
    Turn Markdown into HTML. Visitors write this text, so it is always made safe.
    The mode is not used, but the templates still send it.
    """
    md = markdown.Markdown()
    md.postprocessors.register(RemoveRawHtml(md), 'raw_html', 30)
    md.treeprocessors.register(RemoveUnsafeLinks(md), 'unsafe_links', -10)  # runs last
    return mark_safe(md.convert(text))
