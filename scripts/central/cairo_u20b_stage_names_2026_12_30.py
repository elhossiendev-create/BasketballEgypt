# -*- coding: utf-8 -*-
"""Owner's naming (30 Dec 2026, via Main), Cairo U20 boys — the same rule as the girls:
  8-team round-robin of the finals = «الدور الأول من النهائيات»  (stage 84, was «الدور قبل النهائي»)
  the placement gathering         = «الدورة المجمعة الأولى»      (stage 85, was «الدورة المجمعة»)
  «الدور النهائي» (stage 259) and «الدورة المجمعة الثانية» (342) keep their names.
Idempotent. Usage: cairo_u20b_stage_names_2026_12_30.py [ROOT]
"""
import io, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
NAMES = {84: ('الدور قبل النهائي', 'الدور الأول من النهائيات'),
         85: ('الدورة المجمعة', 'الدورة المجمعة الأولى')}
PAGES = ['p/c-cairo-u20-boys.html', 'p/c-u20-boys.html']

c = sqlite3.connect(DB)
for sid, (old, new) in NAMES.items():
    c.execute('update stages set name_ar=? where id=? and name_ar=?', (new, sid, old))
c.commit()
changed = []
for rel in PAGES:
    p = ROOT + '/' + rel
    try:
        s = io.open(p, encoding='utf8').read()
    except FileNotFoundError:
        continue
    o = s
    for sid, (old, new) in NAMES.items():
        q = re.escape(old)
        s = re.sub(r'(href="#st%d"[^>]*><b>)%s(</b>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(href="#st%d">)%s( \(\d+\))' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(href="st-%d\.html">)%s(</a>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(id="st%d"[^>]*><summary><span>)%s(</span>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(<h3[^>]*>)%s( — المجموعة 1</h3>)' % q, r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(<h3[^>]*>)%s(</h3>)' % q, r'\g<1>%s\g<2>' % new, s)
    s = s.replace('حسب ترتيب الدور قبل النهائي', 'حسب ترتيب الدور الأول من النهائيات')
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        changed.append(rel)
print('boys stage names', {k: v[1] for k, v in NAMES.items()}, '| pages', changed)
