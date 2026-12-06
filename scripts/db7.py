import sqlite3, json, datetime
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
upd = {
    4434: (66, 27),   # الأهلي - المصرية للاتصالات  (خبر 4 ديسمبر)
    4435: (38, 65),   # بتروجيت - الشمس             (خبر 4 ديسمبر)
}
now = datetime.datetime.now().isoformat(timespec='seconds')
for mid, (a, b) in upd.items():
    old = dict(c.execute('SELECT score_a,score_b,status FROM matches WHERE id=?', (mid,)).fetchone())
    if old['score_a'] is not None:
        print('skip, already has score', mid, old)
        continue
    c.execute("UPDATE matches SET score_a=?, score_b=?, status='finished', result_missing=0 WHERE id=?", (a, b, mid))
    c.execute("INSERT INTO match_history(match_id,changed_at,changed_by,change_type,old_values,new_values,reason) VALUES(?,?,?,?,?,?,?)",
              (mid, now, 'instinct-agent', 'result', json.dumps(old, ensure_ascii=False),
               json.dumps({'score_a': a, 'score_b': b, 'status': 'finished'}, ensure_ascii=False),
               'Cairo U14 boys Super stage 4 Dec: result from the site news article of 4 Dec 2026'))
c.commit()
print('done')

# full recompute, match by match
rows = c.execute("""SELECT m.id,m.match_date,m.notes,m.score_a,m.score_b,m.status,ta.name_ar a,tb.name_ar b
   FROM matches m JOIN stages s ON s.id=m.stage_id
   JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
   WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id=1
   ORDER BY m.match_date,m.match_no""").fetchall()
for bp in ('1-4', '5-8'):
    print('\n===== bracket', bp)
    for r in rows:
        n = r['notes'] or ''
        b = '1-4' if ('الأول' in n and 'الرابع' in n) else ('5-8' if 'الخامس' in n else '?')
        if b != bp:
            continue
        print(' ', r['match_date'], r['a'], r['score_a'], '-', r['score_b'], r['b'], r['status'])
