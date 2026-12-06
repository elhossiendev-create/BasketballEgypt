import sqlite3, json, datetime
db = '/tmp/bk/data/multi_v3.db'
c = sqlite3.connect(db)
c.row_factory = sqlite3.Row
upd = {
    4439: (84, 54),   # الأهلي - الشمس  (نهائي السوبر، تحديد المراكز 1-4)
    4438: (65, 43),   # المصرية للاتصالات - بتروجيت
    4437: (67, 85),   # الزهور - الجزيرة
    4436: (75, 56),   # دجلة المعادي - هليوبوليس
}
now = datetime.datetime.now().isoformat(timespec='seconds')
for mid, (a, b) in upd.items():
    old = dict(c.execute('SELECT score_a,score_b,status FROM matches WHERE id=?', (mid,)).fetchone())
    c.execute("UPDATE matches SET score_a=?, score_b=?, status='finished', result_missing=0, version=COALESCE(version,1)+1 WHERE id=?",
              (a, b, mid))
    c.execute("INSERT INTO match_history(match_id,changed_at,changed_by,change_type,old_values,new_values,reason) VALUES(?,?,?,?,?,?,?)",
              (mid, now, 'instinct-agent', 'result',
               json.dumps(old, ensure_ascii=False),
               json.dumps({'score_a': a, 'score_b': b, 'status': 'finished'}, ensure_ascii=False),
               'Cairo U14 boys Super finals, 6 Dec 2026, official Cairo Basketball poster'))
c.commit()
print('updated', len(upd))
for mid in upd:
    r = dict(c.execute('''SELECT m.id,m.match_date,m.round_no,m.match_no,m.score_a,m.score_b,m.status,
                          ta.name_ar a, tb.name_ar b FROM matches m
                          LEFT JOIN teams ta ON ta.id=m.team_a_id LEFT JOIN teams tb ON tb.id=m.team_b_id
                          WHERE m.id=?''', (mid,)).fetchone())
    print(r)
print('history rows:', c.execute('SELECT count(*) FROM match_history').fetchone()[0])
