# -*- coding: utf-8 -*-
"""Super League 2026/27: tip-off times read from the federation platform (21 December round).

Source: the EBF's own competition site (ebl.web.geniussports.com, Allianz Super League 26, the
21 December 2026 schedule), read on 21 December 2026. The widget shows club abbreviations only,
so each game was resolved through its FIBA LiveStats page, which carries the full club names.

Only the tip-off time is written here: the platform does not publish a hall for these games, and
the halls already stored are left as they are. A time of 12:00 AM means «not announced», so no
such value is ever written. Idempotent: a row already carrying the same time is skipped.

Usage: sl_times_from_platform.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv

# match id -> (time, what the platform showed)
TIMES = {
    5198: ('17:00', 'Damanhour SC v Gezira SC — 5:00 PM'),
    5242: ('17:00', 'Canal SC v Itthad SC — 5:00 PM'),
    5241: ('18:00', 'Army SC v Smouha SC — 6:00 PM'),
    5243: ('18:00', 'Petrojet SC v Alexandria Sporting SC — 6:00 PM'),
    5199: ('19:00', 'Heliopolis SC v Ahly SC — 7:00 PM'),
    5200: ('19:00', 'Horse Owners SC v Olympic SC — 7:00 PM'),
    5244: ('20:00', 'Zohour SC v Shooting SC — 8:00 PM'),
}
NOTE = 'موعد المباراة من جدول الاتحاد الرسمي (المنصة الرسمية، ٢١ ديسمبر ٢٠٢٦)'

c = sqlite3.connect(DB)
q = c.execute
changed = 0
for mid, (tm, shown) in TIMES.items():
    row = q("""select m.match_date, m.match_time, ta.name_ar, tb.name_ar from matches m
               join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.id=?""", (mid,)).fetchone()
    if not row:
        print('  missing match', mid)
        continue
    date, cur, a, b = row
    if cur == tm:
        print('  %s %s × %s already %s' % (mid, a, b, tm))
        continue
    print('  %s %s × %s : %s -> %s   [%s]' % (mid, a, b, cur or '—', tm, shown))
    if APPLY:
        q("update matches set match_time=? where id=?", (tm, mid))
        n = (q("select notes from matches where id=?", (mid,)).fetchone() or [''])[0] or ''
        if 'موعد المباراة من جدول الاتحاد' not in n:
            q("update matches set notes=? where id=?", ((n + ' | ' if n else '') + NOTE, mid))
    changed += 1

if APPLY:
    c.commit()
print('%d row(s) %s' % (changed, 'updated' if APPLY else 'would change (run with --apply)'))
