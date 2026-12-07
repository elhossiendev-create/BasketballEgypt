# Add a visible social/contact row to the site footer (.ftr2) on every page.
# Idempotent: pages that already carry data-soc2='1' are skipped.
# Only channels that are live: X @egy_basketball, the WhatsApp channel, and the site email.
# Instagram (closed permanently) and YouTube (existence unconfirmed) are deliberately absent.
import os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'

SVG_X = "<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M18.9 2H22l-6.8 7.8L23 22h-6.3l-4.9-6.4L6.2 22H3l7.3-8.3L2 2h6.4l4.4 5.9L18.9 2Zm-1.1 18h1.7L7.3 3.8H5.5L17.8 20Z'/></svg>"
SVG_WA = "<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.4 1.3 4.8L2 22l5.4-1.3c1.3.7 2.9 1.1 4.6 1.1 5.5 0 10-4.5 10-10S17.5 2 12 2Zm0 18.2c-1.6 0-3-.4-4.3-1.2l-.3-.2-3.2.8.9-3.1-.2-.3A8.2 8.2 0 0 1 12 3.8c4.5 0 8.2 3.7 8.2 8.2s-3.7 8.2-8.2 8.2Z'/></svg>"
SVG_MAIL = "<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M2 5.5A1.5 1.5 0 0 1 3.5 4h17A1.5 1.5 0 0 1 22 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 18.5v-13Zm2.2.5 7.8 5.9L19.8 6H4.2Zm15.8 1.7-7.4 5.6a1 1 0 0 1-1.2 0L4 7.7v10.3h16V7.7Z'/></svg>"

CSS = ("<style data-soc2='1'>"
       ".ftr2 .soc{max-width:1000px;margin:16px auto 0;display:flex;gap:10px;align-items:center;"
       "justify-content:center;flex-wrap:wrap;border-top:1px solid rgba(255,255,255,.2);padding-top:14px}"
       ".ftr2 .soc .lbl{width:100%;text-align:center;color:#FFE3D1;font-size:13px;font-weight:700;margin-bottom:2px}"
       ".ftr2 .soc a{display:inline-flex;align-items:center;gap:8px;color:#FFF4E8!important;text-decoration:none;"
       "font-size:13px;font-weight:700;border:1px solid rgba(255,244,232,.4);border-radius:999px;padding:8px 14px;line-height:1}"
       ".ftr2 .soc a:hover{background:#E8590C;border-color:#E8590C;color:#fff!important}"
       ".ftr2 .soc a svg{flex:none}"
       "@media(max-width:520px){.ftr2 .soc a{font-size:12px;padding:7px 11px}}"
       "</style>")

X_URL = "https://x.com/egy_basketball"
WA_URL = "https://whatsapp.com/channel/0029VbEI2bnEAKWAJflsKr16"
MAIL = "egyptbasketballhub@gmail.com"

def row(en):
    lbl = "Follow us and get in touch" if en else "تابعنا وتواصل معنا"
    lx = "Follow on X" if en else "تابعنا على X"
    lw = "WhatsApp channel" if en else "قناة واتساب"
    lm = "Site email" if en else "إيميل الموقع"
    return ("<div class='soc' data-soc2='1'>"
            "<div class='lbl'>%s</div>"
            "<a href='%s' target='_blank' rel='noopener' aria-label='X'>%s<span dir='ltr'>%s</span></a>"
            "<a href='%s' target='_blank' rel='noopener' aria-label='WhatsApp channel'>%s<span>%s</span></a>"
            "<a href='mailto:%s' aria-label='Email'>%s<span dir='ltr'>%s</span></a>"
            "</div>") % (lbl, X_URL, SVG_X, lx, WA_URL, SVG_WA, lw, MAIL, SVG_MAIL, MAIL)

n = skipped = 0
for dp, dn, fn in os.walk(R):
    if '/.git' in dp or '/node_modules' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf8').read()
        if "class='ftr2'" not in s:
            skipped += 1
            continue
        if "data-soc2='1'" in s:
            continue
        rel = os.path.relpath(p, R)
        en = rel.split(os.sep)[0] in ('en', 'alex-en')
        block = CSS + row(en)
        if "<style data-vcf='1'>" in s:
            s = s.replace("<style data-vcf='1'>", block + "<style data-vcf='1'>", 1)
        elif "</footer>" in s:
            i = s.rfind("</footer>")
            s = s[:i] + block + s[i:]
        else:
            skipped += 1
            continue
        open(p, 'w', encoding='utf8').write(s)
        n += 1
print('social rows added:', n, 'skipped(no footer):', skipped)
