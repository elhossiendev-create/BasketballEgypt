# -*- coding: utf-8 -*-
"""Owner's naming (30 Dec 2026, via Main), Cairo U20 girls:
  8-team round-robin      = «الدور الأول من النهائيات»   (stage 89)
  the 3-match placement   = «الدورة المجمعة الأولى»       (stage 90)
  the new gathering       = «الدورة المجمعة الثانية»       (stage 343, unchanged)
The DB names are set here, and the static parts of the competition pages that a generator does not
rewrite (step nav, نظام البطولة list, the standings heading) are pointed at the right stage.
Idempotent. Usage: cairo_u20_stage_names_2026_12_30.py [ROOT]
"""
import io, re, sqlite3, sys

def _mpl(n):
    return 'مباريات' if 3 <= n <= 10 else 'مباراة'


ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
NAMES = {89: ('الدورة المجمعة الأولى', 'الدور الأول من النهائيات'),
         90: ('مرحلة تحديد المراكز', 'الدورة المجمعة الأولى')}
PAGES = ['p/c-cairo-u20-girls.html', 'p/c-u20-girls.html']
PLAIN = ['p/g-193.html']   # the group page carries the stage name only in its title/meta

c = sqlite3.connect(DB)
for sid, (old, new) in NAMES.items():
    c.execute('update stages set name_ar=? where id=? and name_ar=?', (new, sid, old))
c.commit()
counts = {r[0]: r[1] for r in c.execute('select stage_id, count(*) from matches where stage_id in (89,90) group by stage_id')}

changed = []
for rel in PAGES:
    p = ROOT + '/' + rel
    try:
        s = io.open(p, encoding='utf8').read()
    except FileNotFoundError:
        continue
    o = s
    for sid, (old, new) in NAMES.items():
        s = re.sub(r'(<a class="pv-step" href="#st%d"[^>]*><b>)%s(</b>)' % (sid, re.escape(old)), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(<a class="tl" href="st-%d\.html">)%s(</a>\s*—\s*)\d+' % (sid, re.escape(old)), r'\g<1>%s\g<2>%d %s' % (new, counts.get(sid, 0), _mpl(counts.get(sid, 0))), s)
        s = re.sub(r'(<h3[^>]*>)%s( — )' % re.escape(old), r'\g<1>%s\g<2>' % new, s)
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        changed.append(rel)
for rel in PLAIN:
    p = ROOT + '/' + rel
    try:
        s = io.open(p, encoding='utf8').read()
    except FileNotFoundError:
        continue
    t = s.replace(NAMES[89][0], NAMES[89][1])
    if t != s:
        io.open(p, 'w', encoding='utf8').write(t)
        changed.append(rel)
print('stage names', {k: v[1] for k, v in NAMES.items()}, '| pages changed', changed)
