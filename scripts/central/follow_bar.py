#!/usr/bin/env python3
"""Inject the sticky 'follow us' bar (X / Facebook) into every site page.
Idempotent: pages already carrying the marker are skipped.
Usage: python3 follow_bar.py /tmp/gm [--dry]
Owner rule: real account URLs only. X = https://x.com/egy_basketball.
Facebook stays hidden until a verified page URL is supplied (FB_URL below).
"""
import os
import sys

X_URL = "https://x.com/egy_basketball"
FB_URL = ""  # set only when the owner supplies the real page URL

MARK = 'id="bbFollow"'


def snippet(lang):
    ar = lang != "en"
    xlabel = "تابعنا على X" if ar else "Follow us on X"
    fblabel = "تابعنا على فيسبوك" if ar else "Follow us on Facebook"
    side = "left" if ar else "right"
    fb = ""
    if FB_URL:
        fb = f"""
<a class="bbf-p" href="{FB_URL}" target="_blank" rel="noopener" aria-label="{fblabel}" title="{fblabel}">
<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" fill="currentColor"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.7-3.9 1.1 0 2.2.2 2.2.2v2.4h-1.2c-1.2 0-1.6.8-1.6 1.6V12h2.7l-.4 2.9h-2.3v7A10 10 0 0 0 22 12z"/></svg>
<span class="bbf-t">{fblabel}</span></a>"""
    return f"""<div {MARK} dir="rtl" data-side="{side}">
<style>
html{{scroll-padding-bottom:70px}}
body{{padding-bottom:64px!important}}
#bbFollow{{position:fixed;bottom:16px;{side}:16px;z-index:9998;display:flex;gap:8px;align-items:center;font-family:inherit;-webkit-tap-highlight-color:transparent}}
#bbFollow a.bbf-p{{display:inline-flex;align-items:center;gap:6px;padding:7px 11px;border-radius:999px;background:#1B2A41;color:#FFF4E8!important;text-decoration:none!important;font-size:12px;font-weight:700;line-height:1;box-shadow:0 3px 10px rgba(27,42,65,.28);opacity:.88;transition:opacity .15s,transform .15s}}
#bbFollow a.bbf-p:hover,#bbFollow a.bbf-p:focus{{opacity:1;transform:translateY(-1px)}}
#bbFollow a.bbf-p.bbf-x{{background:#111}}
#bbFollow .bbf-c{{border:0;background:#1B2A41;color:#FFF4E8;width:20px;height:20px;border-radius:50%;font-size:12px;line-height:1;cursor:pointer;opacity:.6;padding:0;box-shadow:0 2px 6px rgba(27,42,65,.25)}}
#bbFollow .bbf-c:hover{{opacity:1}}
@media(max-width:600px){{
body{{padding-bottom:56px!important}}
#bbFollow{{bottom:12px;{side}:10px;gap:6px}}
#bbFollow a.bbf-p{{padding:9px;border-radius:50%;opacity:.85}}
#bbFollow .bbf-t{{display:none}}
}}
</style>
<a class="bbf-p bbf-x" href="{X_URL}" target="_blank" rel="noopener" aria-label="{xlabel}" title="{xlabel}">
<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="currentColor"><path d="M18.9 2H22l-7 8 8.2 12h-6.4l-5-7.3L5.9 22H2.8l7.5-8.6L2.4 2h6.6l4.5 6.6L18.9 2zm-1.1 18h1.7L7.3 3.8H5.5L17.8 20z"/></svg>
<span class="bbf-t">{xlabel}</span></a>{fb}
<button class="bbf-c" type="button" aria-label="{"إخفاء" if ar else "Hide"}" onclick="try{{localStorage.setItem('bb_follow_hide','1')}}catch(e){{}};document.getElementById('bbFollow').style.display='none';document.body.style.paddingBottom='0'">&#215;</button>
</div>
<script>try{{if(localStorage.getItem('bb_follow_hide')==='1'){{document.getElementById('bbFollow').style.display='none';document.body.style.paddingBottom='0'}}}}catch(e){{}}</script>
"""


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"
    dry = "--dry" in sys.argv
    n = skip = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules")]
        for f in fn:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if MARK in s or "</body>" not in s:
                skip += 1
                continue
            lang = "ar"
            low = s[:2000].lower()
            if "lang='en'" in low or 'lang="en"' in low or "lang='en-us'" in low:
                lang = "en"
            sn = snippet(lang)
            s2 = s.replace("</body>", sn + "</body>", 1)
            if not dry:
                open(p, "w", encoding="utf-8").write(s2)
            n += 1
    print(f"injected={n} skipped={skip}")


if __name__ == "__main__":
    main()
