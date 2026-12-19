#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every article carries the owner's byline and the site's contact address (owner rule, 19 Dec 2026).

Arabic: «إعداد: الحسين محمود محمد» then the contact address. English: «Prepared by: Elhossien Mohamed»
then the contact address. No titles, no other names.

Used by the news generators (news_pages.py, en_twin_news.py) and runnable as a sweep:
  news_signature.py ROOT [--dry]
"""
import glob
import io
import os
import re
import sys

EMAIL = "elhossien@egybasketball.com"
AR_BY = "إعداد: الحسين محمود محمد"
EN_BY = "Prepared by: Elhossien Mohamed"
AR_BLOCK = ('<p class="dt">%s</p><p class="dt">للتواصل: %s</p>' % (AR_BY, EMAIL))
EN_BLOCK = ('<p class="dt">%s</p><p class="dt">Contact: %s</p>' % (EN_BY, EMAIL))


def apply(page, lang="ar"):
    """Put the byline + contact address at the very end of the article body, once."""
    by, block, contact = (AR_BY, AR_BLOCK, "للتواصل") if lang == "ar" else (EN_BY, EN_BLOCK, "Contact")
    # the site's own address replaces any other contact address an older template carried
    page = re.sub(r'(href=")mailto:[^"]*("\s*style="[^"]*">)[^<]*(</a>)',
                  lambda m: m.group(1) + "mailto:" + EMAIL + m.group(2) + EMAIL + m.group(3), page)
    page = page.replace("Contact: info@egybasketball.com", "Contact: " + EMAIL)
    page = page.replace("للتواصل: info@egybasketball.com", "للتواصل: " + EMAIL)
    if by in page and contact in page:
        return page
    if by in page and contact not in page:
        page = re.sub(r'(<p class="(?:dt|by)"[^>]*>%s</p>)' % re.escape(by),
                      lambda m: m.group(1) + '<p class="dt">%s: %s</p>' % (contact, EMAIL), page, count=1)
        return page
    # end of the article: just before the share row (last one on the page)
    anchor = None
    for m in re.finditer(r'<div class="nsh', page):
        anchor = m
    if anchor is None:
        for m in re.finditer(r'<p class="src">', page):
            anchor = m
    if anchor is None:
        return page
    return page[:anchor.start()] + block + page[anchor.start():]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = (args[0] if args and args[0].startswith("/") else "/tmp/gm").rstrip("/")
    fixed = 0
    for pat, lang in (("p/news-*.html", "ar"), ("en/p/en-news-*.html", "en")):
        for f in glob.glob(os.path.join(root, pat)):
            s = io.open(f, encoding="utf8").read()
            n = apply(s, lang)
            if n != s:
                fixed += 1
                if not dry:
                    io.open(f, "w", encoding="utf8").write(n)
    print("articles updated:", fixed, "(dry)" if dry else "")


if __name__ == "__main__":
    main()
