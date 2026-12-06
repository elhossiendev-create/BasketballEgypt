# -*- coding: utf-8 -*-
"""Shared card helpers for the site builders. See _gen/README.md for the rule."""
import re

AR_DEFAULT = 'https://egybasketball.com/img/og-default-ar.jpg'
EN_DEFAULT = 'https://egybasketball.com/img/coach-team.jpg'


def card_for(lang, slug):
    """Return (absolute url, relative path) of the card for an article slug.

    slug is the article slug without the news-/en-news- prefix.
    AR: img/<slug>.jpg   EN: img/<slug>-en.jpg
    """
    if lang == 'en':
        return 'https://egybasketball.com/img/%s-en.jpg' % slug, 'img/%s-en.jpg' % slug
    return 'https://egybasketball.com/img/%s.jpg' % slug, 'img/%s.jpg' % slug


def apply_card(html, url, lang, body_img_rel=None):
    """Set og:image, twitter:image and the JSON-LD image on a built page."""
    html = re.sub(r"<meta[^>]*property=['\"]og:image['\"][^>]*>",
                  "<meta content='%s' property='og:image'/>" % url, html, count=1)
    html = re.sub(r"<meta[^>]*name=['\"]twitter:image['\"][^>]*>",
                  "<meta content='%s' name='twitter:image'/>" % url, html, count=1)
    html = re.sub(r'"image": \{"@type": "ImageObject", "url": "[^"]*"',
                  '"image": {"@type": "ImageObject", "url": "%s"' % url, html, count=1)
    if body_img_rel:
        html = re.sub(r'(<div class="nw">\s*)<img src="[^"]*"', r'\1<img src="%s"' % body_img_rel, html, count=1)
    return html
