# Give every page WITHOUT the standard .ftr2 footer a compact footer carrying the same
# social/contact row (X, WhatsApp channel, site email). Idempotent via data-socftr='1'.
# Pages that already have .ftr2 are handled by social_icons.py and are skipped here.
import os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'

SVG_X = "<svg viewBox='0 0 24 24' width='17' height='17' fill='currentColor' aria-hidden='true'><path d='M18.9 2H22l-6.8 7.8L23 22h-6.3l-4.9-6.4L6.2 22H3l7.3-8.3L2 2h6.4l4.4 5.9L18.9 2Zm-1.1 18h1.7L7.3 3.8H5.5L17.8 20Z'/></svg>"
SVG_WA = "<svg viewBox='0 0 24 24' width='17' height='17' fill='currentColor' aria-hidden='true'><path d='M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.4 1.3 4.8L2 22l5.4-1.3c1.3.7 2.9 1.1 4.6 1.1 5.5 0 10-4.5 10-10S17.5 2 12 2Zm0 18.2c-1.6 0-3-.4-4.3-1.2l-.3-.2-3.2.8.9-3.1-.2-.3A8.2 8.2 0 0 1 12 3.8c4.5 0 8.2 3.7 8.2 8.2s-3.7 8.2-8.2 8.2Z'/></svg>"
SVG_MAIL = "<svg viewBox='0 0 24 24' width='17' height='17' fill='currentColor' aria-hidden='true'><path d='M2 5.5A1.5 1.5 0 0 1 3.5 4h17A1.5 1.5 0 0 1 22 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 18.5v-13Zm2.2.5 7.8 5.9L19.8 6H4.2Zm15.8 1.7-7.4 5.6a1 1 0 0 1-1.2 0L4 7.7v10.3h16V7.7Z'/></svg>"

CSS = ("<style data-socftr='1'>"
       "footer.socf{background:#1B2A41;color:#FFF4E8;margin-top:28px;padding:20px 16px 16px;"
       "border-top:4px solid #E8590C;font-family:inherit;text-align:center}"
       "footer.socf .sf-in{max-width:1000px;margin:0 auto}"
       "footer.socf .sf-b{font-size:17px;font-weight:700;display:block}"
       "footer.socf .sf-g{color:#FFE3D1;font-size:13px;margin:4px 0 14px;display:block}"
       "footer.socf .sf-r{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}"
       "footer.socf .sf-r a{display:inline-flex;align-items:center;gap:8px;color:#FFF4E8!important;"
       "text-decoration:none;font-size:13px;font-weight:700;border:1px solid rgba(255,244,232,.4);"
       "border-radius:999px;padding:8px 14px;line-height:1}"
       "footer.socf .sf-r a:hover{background:#E8590C;border-color:#E8590C;color:#fff!important}"
       "footer.socf .sf-c{color:#cdd6e2;font-size:12px;margin-top:14px;padding-top:10px;"
       "border-top:1px solid rgba(255,255,255,.2)}"
       "footer.socf .sf-c a{color:#cdd6e2!important}"
       "@media(max-width:520px){footer.socf .sf-r a{font-size:12px;padding:7px 11px}}"
       "</style>")

X_URL = "https://x.com/egy_basketball"
WA_URL = "https://whatsapp.com/channel/0029VbEI2bnEAKWAJflsKr16"
MAIL = "egyptbasketballhub@gmail.com"

def foot(en):
    t = "Supporting Egyptian basketball" if en else "دعم منظومة كرة السلة المصرية"
    lx = "Follow on X" if en else "تابعنا على X"
    lw = "WhatsApp channel" if en else "قناة واتساب"
    cp = "Egy Basketball — egybasketball.com" if en else "Egy Basketball — egybasketball.com"
    return ("<footer class='socf' data-socftr='1'><div class='sf-in'>"
            "<span class='sf-b'>Egy Basketball</span><span class='sf-g'>%s</span>"
            "<div class='sf-r'>"
            "<a href='%s' target='_blank' rel='noopener' aria-label='X'>%s<span dir='ltr'>%s</span></a>"
            "<a href='%s' target='_blank' rel='noopener' aria-label='WhatsApp channel'>%s<span>%s</span></a>"
            "<a href='mailto:%s' aria-label='Email'>%s<span dir='ltr'>%s</span></a>"
            "</div><div class='sf-c'>%s</div></div></footer>") % (t, X_URL, SVG_X, lx, WA_URL, SVG_WA, lw, MAIL, SVG_MAIL, MAIL, cp)

n = 0
for dp, dn, fn in os.walk(R):
    if '/.git' in dp or '/node_modules' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf8').read()
        if "class='ftr2'" in s or "data-socftr='1'" in s:
            continue
        if '</body>' not in s:
            continue
        rel = os.path.relpath(p, R)
        en = rel.split(os.sep)[0] in ('en', 'alex-en')
        i = s.rfind('</body>')
        s = s[:i] + CSS + foot(en) + s[i:]
        open(p, 'w', encoding='utf8').write(s)
        n += 1
print('compact footers added:', n)
