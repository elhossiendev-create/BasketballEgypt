# -*- coding: utf-8 -*-
"""Owner's rule via Main (30 Dec 2026): an 8-team round-robin inside a region's finals is not a
semi-final. Every stage of that shape named «الدور قبل النهائي…» becomes «الدور الأول من النهائيات…»,
keeping any «- الجولة …» suffix. Real knockout semi-finals (2-4 matches) are left alone.

Runs on the DB and on the static parts of the pages that carry the stage name (competition pages,
group pages, stage pages). Idempotent. Usage: finals_round_names_2026_12_30.py [ROOT]
"""
import io, glob, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
STAGES = [18, 25, 26, 29, 272, 56, 61, 66, 72, 76, 77]

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
renames = {}
for sid in STAGES:
    r = c.execute('select name_ar from stages where id=?', (sid,)).fetchone()
    if not r or 'قبل النهائي' not in r['name_ar']:
        continue
    new = r['name_ar'].replace('الدور قبل النهائي', 'الدور الأول من النهائيات').replace('قبل النهائي', 'الدور الأول من النهائيات')
    renames[sid] = (r['name_ar'], new)
    c.execute('update stages set name_ar=? where id=?', (new, sid))
c.commit()
print('renamed', renames)

changed = []
for p in glob.glob(ROOT + '/p/*.html') + glob.glob(ROOT + '/en/p/*.html'):
    s = io.open(p, encoding='utf8', errors='ignore').read()
    o = s
    for sid, (old, new) in renames.items():
        if ('st-%d.html' % sid) not in s and ('#st%d' % sid) not in s:
            continue
        q = re.escape(old)
        s = re.sub(r'(href="#st%d"[^>]*><b>)%s(</b>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(href="#st%d">)%s( \(\d+\))' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(href="st-%d\.html">)%s(</a>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(id="st%d"[^>]*><summary><span>)%s(</span>)' % (sid, q), r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(<h3[^>]*>)%s( — المجموعة \d+</h3>)' % q, r'\g<1>%s\g<2>' % new, s)
        s = re.sub(r'(<h3[^>]*>)%s(</h3>)' % q, r'\g<1>%s\g<2>' % new, s)
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        changed.append(os.path.basename(p))
print('pages changed', len(changed))
