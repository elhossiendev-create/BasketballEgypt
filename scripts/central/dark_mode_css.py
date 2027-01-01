# -*- coding: utf-8 -*-
"""الوضع الليلي (الدارك مود) — تباين واضح لأسماء الفرق وكل نص الماتشات.

المالك (عبر Main، ١ يناير ٢٠٢٧ ١٠:٥٦ م): أسماء الفرق مش واضحة على اللابتوب في الدارك مود؛
عايزها بيضاء واضحة، ومعاها الوقت والنتيجة واسم البطولة، من غير ما اللايت مود يتغير.

الطريقة: بلوك CSS واحد داخل @media (prefers-color-scheme: dark) بيتحقن في كل صفحة قبل </head>
(وبيان color-scheme عشان متصفح كروم يبطل يعكس الألوان لوحده ويستخدم ألواننا). اللايت مود
مش بيتلمس لأنه كله جوه الميديا كويري. idempotent: البلوك بين العلامتين بيتستبدل.
Usage: dark_mode_css.py [ROOT]
"""
import io, os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
START, END = '<!--DM:start-->', '<!--DM:end-->'
CSS = """<style id="dm-dark">@media (prefers-color-scheme: dark){
:root{color-scheme:dark}
html body{background:#0d1621!important;color:#e9f0f7!important}
html body h1,html body h2,html body h3,html body h4,html body h5{color:#f6f9fc!important}
html body p,html body li,html body .post-body p,html body .post-body li{color:#e3ecf5!important}
html body a{color:#ff9d5c!important}
/* كروت الماتشات */
html body .mc{background:#16212f!important;border-color:#2f425a!important}
html body .mc a.tl,html body .mc .vs,html body .mc .vs a,html body .mc .vsm{color:#ffffff!important}
html body .mc b,html body .mc strong{color:#ffffff!important}
html body .mc small{color:#c3d3e4!important}
html body .mc small a{color:#ffb07a!important}
/* الرئيسية v2h */
html body .v2h-card{background:#16212f!important;border-color:#2f425a!important}
html body .v2h-card b,html body .v2h-card .v2h-ml,html body .v2h-card a{color:#ffffff!important}
html body .v2h-card small,html body .v2h-sub{color:#b9c9da!important}
html body .v2h-block{background:transparent!important}
html body ol li,html body ul li,html body ol li a,html body ul li a,html body .post-body li a{color:#e9f0f7!important}
html body ol li a:hover,html body ul li a:hover{color:#ffb07a!important}
/* الجداول */
html body table th{background:#1B2A41!important;color:#ffffff!important;border-color:#2f425a!important}
html body table td{color:#e9f0f7!important;border-color:#2f425a!important;background:transparent!important}
html body table tr:nth-child(even) td{background:#131d29!important}
html body .tw{background:transparent!important}
html body div[style*="background:#FFF4E8"],html body p[style*="background:#FFF4E8"]{background:#1b2735!important;color:#e9f0f7!important}
html body button.cp{background:#22303f!important;color:#e9f0f7!important;border-color:#3a4f68!important}
}

html body .post-body,html body article,html body .post-outer,html body .post,html body main,html body .centered-bottom,html body #page_body,html body .blog-posts,html body .post-outer-container,html body .container.section,html body .clearboth{background:#0d1621!important}
html body .nw,html body .gt-wrap{background:transparent!important}
html body table tbody tr:nth-child(odd) td,html body table tbody tr:nth-child(even) td{background:transparent!important}
html body table tbody tr:nth-child(even) td{background:#131d29!important}
html body .nw .bx,html body .as li{background:#1b2735!important;color:#e9f0f7!important;border-color:#3a4f68!important}
</style>"""


def proc(path):
    try:
        s = io.open(path, encoding='utf8').read()
    except Exception:
        return 0
    if '</body>' not in s:
        return 0
    block = START + CSS + END
    if START in s and END in s:
        i = s.index(START); j = s.index(END) + len(END)
        new = s[:i] + block + s[j:]
    else:
        new = s.replace('</body>', block + '</body>', 1)
    if new != s:
        io.open(path, 'w', encoding='utf8').write(new)
        return 1
    return 0


n = 0
for d in ('p', 'en/p', 'en'):
    full = os.path.join(ROOT, d)
    if not os.path.isdir(full):
        continue
    for f in os.listdir(full):
        if f.endswith('.html'):
            n += proc(os.path.join(full, f))
for f in os.listdir(ROOT):
    if f.endswith('.html'):
        n += proc(os.path.join(ROOT, f))
print('dark css written:', n)
