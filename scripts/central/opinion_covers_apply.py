#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish opinion covers (كريم/كافر رأي المعلق) on the pages they belong to.

A cover is an image made with scripts/central/opinion_cover.py plus a title; it is
recorded in data/opinion-covers.json and injected here, so it survives the nightly
rebuild. Each entry gets a block on:
  - p/m-<match_id>.html            (match page, Arabic)
  - en/p/m-<match_id>.html         (match page, English twin)
  - comp_page / comp_page_en       (competition centre, top of the body)
An empty "audio" slot leaves an invisible <!--AUDIO:...--> marker for the voice
note; nothing is promised in visible text until the clip exists.

Idempotent: guarded by <!--OPINION:<slug>--> ... <!--/OPINION:<slug>-->.
Run: python3 scripts/central/opinion_covers_apply.py /tmp/gm
"""
import json, os, re, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"
DATA = os.path.join(REPO, "data/opinion-covers.json")


def block(e, lang="ar"):
    slug = e["slug"]
    ar = lang == "ar"
    title = e["title_ar"] if ar else e["title_en"]
    sub = e.get("sub_ar" if ar else "sub_en") or ""
    alt = e.get("alt_ar" if ar else "alt_en") or title
    direction = "rtl" if ar else "ltr"
    align = "right" if ar else "left"
    sub_html = ('<p class="src" style="font-size:13px;color:#6b7280;margin:8px 0 0;text-align:%s">%s</p>'
                % (align, sub)) if sub else ""
    audio = ('<audio controls preload="none" style="width:100%%;margin-top:10px" src="%s"></audio>'
             % e["audio"]) if e.get("audio") else "<!--AUDIO:%s:voice-note-slot--> <!-- يتحط هنا الفويس لما يوصل -->" % slug
    return (
        '<!--OPINION:%(slug)s-->'
        '<section class="opn" dir="%(dir)s" style="margin:18px 0 10px;padding:14px 14px 12px;'
        'border:1px solid #E8590C;border-radius:16px;background:#FFF4E8;text-align:%(align)s">'
        '<h2 style="font-size:1.12em;margin:0 0 10px;color:#1B2A41;line-height:1.6">%(title)s</h2>'
        '<a href="%(img)s" target="_blank" rel="noopener">'
        '<img src="%(img)s" width="%(w)d" height="%(h)d" alt="%(alt)s" loading="lazy" decoding="async" '
        'style="display:block;margin:0 auto;max-width:100%%;height:auto;border-radius:12px"></a>'
        '%(sub)s%(audio)s'
        '</section>'
        '<!--/OPINION:%(slug)s-->'
    ) % {"slug": slug, "dir": direction, "align": align, "title": title, "img": e["image"],
         "w": e.get("w", 1080), "h": e.get("h", 1350), "alt": alt, "sub": sub_html, "audio": audio}


def inject(path, e, lang, where):
    f = os.path.join(REPO, path)
    if not os.path.exists(f):
        print("missing:", path)
        return False
    h = open(f, encoding="utf-8").read()
    # a moved page is a redirect stub: patch the page it points at
    mred = re.search(r'location\.replace\("([^"?]+)', h)
    if mred:
        tgt = mred.group(1).lstrip("/")
        if tgt != path and os.path.exists(os.path.join(REPO, tgt)):
            print("follow redirect:", path, "->", tgt)
            return inject(tgt, e, lang, where)
    tag = "<!--OPINION:%s-->" % e["slug"]
    blk = block(e, lang)
    if tag in h:  # refresh in place
        h = re.sub(re.escape(tag) + r".*?<!--/OPINION:" + re.escape(e["slug"]) + r"-->", blk, h, flags=re.S)
        open(f, "w", encoding="utf-8").write(h)
        print("refreshed:", path)
        return True
    if where == "end":
        i = h.rfind("</div></div><div class='post-bottom'>")
        if i < 0:
            i = h.rfind("</div><div class='post-bottom'>")
        if i < 0:
            print("no anchor:", path)
            return False
        h = h[:i] + blk + h[i:]
    else:  # top of the post body
        m = re.search(r"<div class='post-body entry-content float-container'[^>]*>", h)
        if not m:
            print("no body:", path)
            return False
        h = h[:m.end()] + blk + h[m.end():]
    open(f, "w", encoding="utf-8").write(h)
    print("patched:", path)
    return True


def main():
    entries = json.load(open(DATA, encoding="utf-8"))
    for e in entries:
        mid = e.get("match_id")
        if mid:
            inject("p/m-%d.html" % mid, e, "ar", "end")
            inject("en/p/m-%d.html" % mid, e, "en", "end")
        if e.get("comp_page"):
            inject(e["comp_page"], e, "ar", "top")
        if e.get("comp_page_en"):
            inject(e["comp_page_en"], e, "en", "top")


if __name__ == "__main__":
    main()
