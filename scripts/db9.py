import sqlite3, json, datetime
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
now = datetime.datetime.now().isoformat(timespec='seconds')
# 4433 هليوبوليس (a) - الجزيرة (b) 4 Dec: article says Gezira beat Heliopolis 66-42
mid, a, b = 4433, 42, 66
old = dict(c.execute('SELECT score_a,score_b,status FROM matches WHERE id=?', (mid,)).fetchone())
if old['score_a'] is None:
    c.execute("UPDATE matches SET score_a=?,score_b=?,status='finished',result_missing=0 WHERE id=?", (a, b, mid))
    c.execute("INSERT INTO match_history(match_id,changed_at,changed_by,change_type,old_values,new_values,reason) VALUES(?,?,?,?,?,?,?)",
              (mid, now, 'instinct-agent', 'result', json.dumps(old, ensure_ascii=False),
               json.dumps({'score_a': a, 'score_b': b, 'status': 'finished'}, ensure_ascii=False),
               'Cairo U14 Super 4 Dec: site news article "الجزيرة يحسم نهائي السوبر على حساب هليوبوليس 66-42"'))
    c.commit()
    print('added 4433')
else:
    print('4433 already', old)

rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
rows = c.execute("""SELECT m.id,m.match_date,m.notes,m.score_a,m.score_b,m.status,ta.name_ar a,tb.name_ar b
   FROM matches m JOIN stages s ON s.id=m.stage_id
   JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
   WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id=1
   ORDER BY m.match_date,m.match_no""").fetchall()
for bp in ('1-4', '5-8'):
    print('\n=== bracket', bp)
    st = {}
    log = {}
    for r in rows:
        n = r['notes'] or ''
        b2 = '1-4' if ('الأول' in n and 'الرابع' in n) else ('5-8' if 'الخامس' in n else '?')
        if b2 != bp:
            continue
        for name in (r['a'], r['b']):
            st.setdefault(name, dict(p=0, w=0, l=0, pf=0, pa=0))
            log.setdefault(name, [])
        if r['score_a'] is None:
            log[r['a']].append('%s: ملهاش نتيجة (%s × %s)' % (r['match_date'], r['a'], r['b']))
            log[r['b']].append('%s: ملهاش نتيجة (%s × %s)' % (r['match_date'], r['a'], r['b']))
            continue
        sa, sb = st[r['a']], st[r['b']]
        sa['p'] += 1; sb['p'] += 1
        sa['pf'] += r['score_a']; sa['pa'] += r['score_b']
        sb['pf'] += r['score_b']; sb['pa'] += r['score_a']
        if r['score_a'] > r['score_b']:
            sa['w'] += 1; sb['l'] += 1; res = 'فوز'
        else:
            sb['w'] += 1; sa['l'] += 1; res = 'خسارة'
        log[r['a']].append('%s: %s %d-%d %s → %s' % (r['match_date'], r['a'], r['score_a'], r['score_b'], r['b'], 'فوز' if r['score_a'] > r['score_b'] else 'خسارة'))
        log[r['b']].append('%s: %s %d-%d %s → %s' % (r['match_date'], r['b'], r['score_b'], r['score_a'], r['a'], 'فوز' if r['score_b'] > r['score_a'] else 'خسارة'))
    tab = []
    for name, v in st.items():
        pts = v['w'] * rule['win_pts'] + v['l'] * rule['loss_pts']
        tab.append((pts, v['pf'] - v['pa'], v['pf'], name, v))
    tab.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    for i, (pts, diff, pf, name, v) in enumerate(tab, 1):
        print('%d. %s | لعب %d فاز %d خسر %d | له %d عليه %d | فرق %+d | نقاط %d' % (i, name, v['p'], v['w'], v['l'], v['pf'], v['pa'], diff, pts))
    for name, v in st.items():
        print('   --', name)
        for l in log[name]:
            print('      ', l)
