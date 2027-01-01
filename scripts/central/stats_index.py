# -*- coding: utf-8 -*-
"""صفحة stats.html = فهرس كل صفحات الإحصائيات الموجودة (كل فريق/بطولة بلينك).

المالك (عبر Main، ١ يناير ٢٠٢٧ ١١:١١ م): كل فريق عنده إحصائيات لازم يبان على stats.html
بلينك واضح. السكربت بيلقط كل p/*-stats.html (غير stats.html نفسه) ويبني قائمة منظمة
بالبطولة/المرحلة، وكل سطر لينك. idempotent: البلوك بين العلامتين بيتستبدل.
Usage: stats_index.py [ROOT]
"""
import html, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
P = os.path.join(ROOT, 'p')
START, END = '<!--SI:start-->', '<!--SI:end-->'
E = html.escape


def title_of(path):
    s = io.open(path, encoding='utf8').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    t = re.sub(r'\s+', ' ', m.group(1)).strip() if m else os.path.basename(path)
    return t.split('|')[0].strip()


items = []
for f in sorted(os.listdir(P)):
    if not f.endswith('-stats.html') or f == 'stats.html':
        continue
    items.append((title_of(os.path.join(P, f)), f))


def group_key(t):
    if 'ناشئات تحت ١٤' in t or 'ناشئات تحت 14' in t:
        return 'ناشئات تحت ١٤ سنة'
    if 'ناشئين تحت ١٤' in t or 'ناشئين تحت 14' in t:
        return 'ناشئين تحت ١٤ سنة'
    if 'ناشئات تحت ١٨' in t:
        return 'ناشئات تحت ١٨ سنة'
    if 'ناشئين تحت ١٨' in t:
        return 'ناشئين تحت ١٨ سنة'
    if 'ناشئات تحت ١٦' in t or 'ناشئين تحت ١٦' in t:
        return 'تحت ١٦ سنة'
    return 'إحصائيات أخرى'


groups = {}
for t, f in items:
    groups.setdefault(group_key(t), []).append((t, f))

out = [START, '<div class="nw"><h2>كل صفحات الإحصائيات</h2>',
       '<p>كل فريق أو بطولة عندها كشف إحصائيات رسمي ليها صفحة هنا — اضغط على الاسم:</p>']
for g in sorted(groups):
    out.append('<h3>%s</h3><ul>' % E(g))
    for t, f in sorted(groups[g]):
        out.append('<li><a href="%s">%s</a></li>' % (E(f), E(t)))
    out.append('</ul>')
out.append('<p style="color:#666;font-size:13px">العدد: %d صفحة إحصائيات.</p></div>' % len(items))
out.append(END)
block = ''.join(out)

p = os.path.join(P, 'stats.html')
s = io.open(p, encoding='utf8').read()
if START in s and END in s:
    i = s.index(START); j = s.index(END) + len(END)
    new = s[:i] + block + s[j:]
else:
    m = re.search(r'(<h1[^>]*>.*?</h1>)', s, re.S)
    if not m:
        print('no anchor'); sys.exit(1)
    new = s[:m.end()] + block + s[m.end():]
if new != s:
    io.open(p, 'w', encoding='utf8').write(new)
    print('stats index: %d pages linked' % len(items))
else:
    print('stats index: unchanged (%d)' % len(items))
