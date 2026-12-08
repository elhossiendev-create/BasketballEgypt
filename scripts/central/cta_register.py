#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add a «سجّل في الدليل» call-to-action to the homepage and to region, club and
academy pages (Arabic and English). Idempotent: guarded by the CTA-REG marker.

Placement: on the two homepages the card sits at the top of <main>; on content
pages it goes after the last </section>, else just before </body>.
Run: python3 scripts/central/cta_register.py /tmp/gm
"""
import glob, os, re, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"

CSS = ("<style id='cta-reg-css'>"
       ".cta-reg{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;"
       "background:linear-gradient(135deg,#1B2A41 0%,#22364f 100%);border:3px solid #E8590C;border-radius:18px;"
       "padding:16px 20px;margin:20px auto;max-width:940px;box-shadow:0 10px 24px rgba(0,0,0,.18);font-family:inherit}"
       ".cta-reg b{display:block;color:#FFF4E8;font-weight:900;font-size:19px;line-height:1.4}"
       ".cta-reg span{display:block;color:#FFC9A8;font-size:14px;font-weight:700;margin-top:4px}"
       ".cta-reg a{background:#E8590C;color:#FFF4E8!important;text-decoration:none;font-weight:900;padding:13px 24px;"
       "border-radius:12px;font-size:16px;white-space:nowrap;box-shadow:0 4px 12px rgba(232,89,12,.35)}"
       ".cta-reg a:hover{background:#c94a08}"
       "@media(max-width:600px){.cta-reg{padding:14px}.cta-reg a{width:100%;text-align:center}}"
       "</style>")

AR = ("<!--CTA-REG-->" + CSS +
      "<div class='cta-reg'><div><b>سجّل في دليل كرة السلة</b>"
      "<span>لاعب · مدرب · حكم · نادي · أكاديمية · ملعب</span></div>"
      "<a href='/p/register.html'>سجّل في الدليل</a></div>")
EN = ("<!--CTA-REG-->" + CSS +
      "<div class='cta-reg'><div><b>Register in the basketball directory</b>"
      "<span>Player · Coach · Referee · Club · Academy · Court</span></div>"
      "<a href='/en/p/en-register.html'>Register now</a></div>")


def block_for(path, html):
    lang = re.search(r"<html[^>]*\blang=['\"]?([a-zA-Z-]+)", html)
    return EN if (lang and lang.group(1).lower().startswith("en")) else AR


def insert(html, block, homepage):
    if homepage:
        m = re.search(r"<main\b[^>]*>", html)
        if m:
            return html[:m.end()] + block + html[m.end():]
    i = html.rfind("</section>")
    if i > 0:
        j = i + len("</section>")
        return html[:j] + block + html[j:]
    i = html.rfind("</body>")
    if i > 0:
        return html[:i] + block + html[i:]
    return None


def targets():
    out = [("index.html", True), ("en/index.html", True)]
    for pat in ("p/z-*.html", "p/club-*.html", "p/academy-*.html", "p/learn-*academy*.html",
                "p/t-*-academy*.html", "p/club-*academy*.html",
                "en/p/z-*.html", "en/p/club-*.html", "en/p/*academy*.html"):
        for f in glob.glob(os.path.join(REPO, pat)):
            out.append((os.path.relpath(f, REPO), False))
    seen, uniq = set(), []
    for f, hp in out:
        if f not in seen:
            seen.add(f)
            uniq.append((f, hp))
    return uniq


def main():
    done = skipped = failed = 0
    for rel, hp in targets():
        p = os.path.join(REPO, rel)
        if not os.path.exists(p):
            continue
        h = open(p, encoding="utf-8").read()
        if "<!--CTA-REG-->" in h:
            skipped += 1
            continue
        block = block_for(p, h)
        new = insert(h, block, hp)
        if not new:
            failed += 1
            print("no anchor:", rel)
            continue
        open(p, "w", encoding="utf-8").write(new)
        done += 1
    print("cta: added", done, "already", skipped, "failed", failed)


if __name__ == "__main__":
    main()
