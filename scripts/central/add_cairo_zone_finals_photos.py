#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the Cairo Zone Finals hall photos (user-supplied, 8 Dec 2026) to:
   - p/news-ahly-cairo-u14g-champion-2026-12-07.html  (two hall/atmosphere photos)
   - p/c-u14-girls.html, p/c-u16-boys.html            (one banner photo, top of body)
   - the English twin of the champion article, when it exists.
Idempotent: guarded by the PHOTOS marker comment.
Source JPEGs are read from /downloads; WebP copies are written to img/.
Run: python3 scripts/central/add_cairo_zone_finals_photos.py /tmp/gm
"""
import os, re, sys, sqlite3
from PIL import Image, ImageOps

REPO = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"
IMG = os.path.join(REPO, "img")
DB = "/tmp/central/multi_v3.db"

SRC = {
    "cairo-zone-finals-banner-2026": "/downloads/image-bdbe0860.jpg",
    "cairo-zone-finals-champions-wall-2026": "/downloads/image-a7c3bf16.jpg",
    "cairo-zone-finals-champions-letters-2026": "/downloads/image-cfeb11b7.jpg",
}
W = 1200

def build_webp():
    out = {}
    for slug, src in SRC.items():
        dst = os.path.join(IMG, slug + ".webp")
        im = Image.open(src)
        im = ImageOps.exif_transpose(im).convert("RGB")
        h = round(im.height * W / im.width)
        im = im.resize((W, h), Image.LANCZOS)
        im.save(dst, "WEBP", quality=82, method=6)
        out[slug] = (W, h)
        print("wrote", dst, W, h, os.path.getsize(dst), "bytes")
    return out

def figure(slug, w, h, alt, cap, maxw=720):
    return ('<figure style="margin:6px auto 16px;max-width:%dpx">'
            '<img src="/img/%s.webp" width="%d" height="%d" alt="%s" '
            'loading="lazy" decoding="async" style="display:block;margin:0 auto;max-width:100%%;height:auto;border-radius:12px">'
            '<figcaption class="src" style="text-align:center;font-size:13px;color:#6b7280;margin-top:6px">%s</figcaption>'
            '</figure>') % (maxw, slug, w, h, alt, cap)

CAP = "صالة النهائيات — نهائيات منطقة القاهرة لكرة السلة. تصوير: الحسين محمود محمد"

def patch_news(dims):
    f = os.path.join(REPO, "p/news-ahly-cairo-u14g-champion-2026-12-07.html")
    h = open(f, encoding="utf-8").read()
    if "<!--PHOTOS-->" in h:
        print("news: already patched"); return
    w1, h1 = dims["cairo-zone-finals-champions-wall-2026"]
    w2, h2 = dims["cairo-zone-finals-champions-letters-2026"]
    block = ("<!--PHOTOS-->"
             + figure("cairo-zone-finals-champions-wall-2026", w1, h1,
                      "بانر نهائيات منطقة القاهرة لكرة السلة على صالة النهائيات وحروف CHAMPIONS أمامه", CAP)
             + figure("cairo-zone-finals-champions-letters-2026", w2, h2,
                      "حروف CHAMPIONS البيضاء أمام بانر نهائيات منطقة القاهرة لكرة السلة داخل صالة النهائيات", CAP))
    # insert after the first paragraph inside the post body
    m = re.search(r"(<div class='post-body entry-content float-container'[^>]*>.*?</p>)", h, re.S)
    assert m, "post body not found"
    h = h[:m.end()] + block + h[m.end():]
    # og:image / twitter:image -> the hall photo
    h = h.replace("https://egybasketball.com/img/og-default-ar.jpg",
                  "https://egybasketball.com/img/cairo-zone-finals-champions-wall-2026.webp")
    h = h.replace('<meta content=\'1200\' property=\'og:image:width\'/>',
                  '<meta content=\'%d\' property=\'og:image:width\'/>' % w1)
    h = h.replace('<meta content=\'630\' property=\'og:image:height\'/>',
                  '<meta content=\'%d\' property=\'og:image:height\'/>' % h1)
    open(f, "w", encoding="utf-8").write(h)
    print("news: patched")

def patch_comp(page, dims, alt):
    f = os.path.join(REPO, page)
    h = open(f, encoding="utf-8").read()
    if "<!--PHOTOS-->" in h:
        print(page, "already patched"); return
    w, hh = dims["cairo-zone-finals-banner-2026"]
    block = "<!--PHOTOS-->" + figure("cairo-zone-finals-banner-2026", w, hh, alt,
                                     "صالة النهائيات — نهائيات منطقة القاهرة لكرة السلة. تصوير: الحسين محمود محمد")
    m = re.search(r"<div class='post-body entry-content float-container'[^>]*>", h)
    assert m, page + ": body not found"
    h = h[:m.end()] + block + h[m.end():]
    open(f, "w", encoding="utf-8").write(h)
    print(page, "patched")


def patch_en(dims):
    f = os.path.join(REPO, "en/p/en-news-ahly-cairo-u14g-champion-2026-12-07.html")
    if not os.path.exists(f):
        print("en: missing"); return
    h = open(f, encoding="utf-8").read()
    if "<!--PHOTOS-->" in h:
        print("en: already patched"); return
    w1, h1 = dims["cairo-zone-finals-champions-wall-2026"]
    w2, h2 = dims["cairo-zone-finals-champions-letters-2026"]
    cap = "The finals hall, Cairo Basketball Zone Finals. Photo: Elhossien Mohamed"
    block = ("<!--PHOTOS-->"
             + figure("cairo-zone-finals-champions-wall-2026", w1, h1,
                      "Cairo Basketball Zone Finals banner inside the finals hall with CHAMPIONS letters in front", cap)
             + figure("cairo-zone-finals-champions-letters-2026", w2, h2,
                      "White CHAMPIONS letters in front of the Cairo Basketball Zone Finals banner", cap))
    m = re.search(r"(<h1 class=\"post-title entry-title\".*?</h1>.*?</p>)", h, re.S)
    if not m:
        m = re.search(r"(<div class='post-body entry-content float-container'[^>]*>.*?</p>)", h, re.S)
    assert m, "en body not found"
    h = h[:m.end()] + block + h[m.end():]
    open(f, "w", encoding="utf-8").write(h)
    print("en: patched")

def db_note(dims):
    try:
        c = sqlite3.connect(DB)
        w, hh = dims["cairo-zone-finals-champions-wall-2026"]
        c.execute("UPDATE news SET image=?, image_w=?, image_h=?, image_alt=? WHERE slug=?",
                  ("/img/cairo-zone-finals-champions-wall-2026.webp", w, hh,
                   "بانر نهائيات منطقة القاهرة لكرة السلة على صالة النهائيات وحروف CHAMPIONS أمامه",
                   "ahly-cairo-u14g-champion-2026-12-07"))
        c.commit()
        print("db: image columns set, rows", c.total_changes)
    except Exception as e:
        print("db: skipped", e)

if __name__ == "__main__":
    dims = build_webp()
    patch_news(dims)
    patch_comp("p/c-u14-girls.html", dims,
               "بانر نهائيات منطقة القاهرة لكرة السلة داخل الصالة قبل انطلاق النهائيات")
    patch_comp("p/c-u16-boys.html", dims,
               "بانر نهائيات منطقة القاهرة لكرة السلة داخل الصالة قبل انطلاق النهائيات")
    patch_en(dims)
    db_note(dims)
