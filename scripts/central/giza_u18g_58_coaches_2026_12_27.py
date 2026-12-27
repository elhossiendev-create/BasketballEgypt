# -*- coding: utf-8 -*-
"""مدربو تحديد المراكز ٥–٨ — ناشئات تحت ١٨ منطقة الجيزة (٢٦/٢٧).

Source: the names exactly as the owner sent them (via Main, 27 Dec 2026):
  مصر للتأمين (أ): كابتن خالد الدبس · يحي معتز
  حدائق الأهرام: معاذ حسني
  ٦ أكتوبر: مهاب عمرو
  نيو جيزة (ب): كابتن روماني · يوسف عبدالباري

Site rule: «كابتن» never stands in front of a bare first name, so the coach the sheet gives as a first
name only (روماني, New Giza B) is NOT registered or published until the owner sends his full name.

Writes coaches + coach_assignments (tournament 42, season 2026/27, role مدير فني). Pages are built by
coaches_pages.py from these rows. Idempotent.
Usage: giza_u18g_58_coaches_2026_12_27.py
"""
import datetime
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, SEASON, ROLE = 42, 1, 'مدير فني'
TODAY = datetime.date.today().isoformat()
SITE = 'https://egybasketball.com'
NOTE = 'المالك عبر Main — ٢٧ ديسمبر ٢٠٢٦ (مدربو تحديد المراكز ٥–٨ ناشئات ١٨ منطقة الجيزة)'

# (team_id, name, honorific, slug)
COACHES = [
    (269, 'خالد الدبس', 'كابتن', 'coach-khaled-el-dabas.html'),
    (269, 'يحي معتز', 'كابتن', 'coach-yehia-moataz.html'),
    (217, 'معاذ حسني', 'كابتن', 'coach-moaz-hosny.html'),
    (207, 'مهاب عمرو', 'كابتن', 'coach-mohab-amr.html'),
    (276, 'يوسف عبدالباري', 'كابتن', 'coach-youssef-abdelbary.html'),
]


def main():
    c = sqlite3.connect(DB)
    out = []
    for team_id, name, hon, slug in COACHES:
        row = c.execute('select id from coaches where name=?', (name,)).fetchone()
        if row:
            cid = row[0]
            c.execute("update coaches set honorific=?, profile_slug=?, source_kind='owner', fetched_at=?, note=? "
                      "where id=?", (hon, slug, TODAY, NOTE, cid))
        else:
            cid = c.execute("insert into coaches(name,honorific,profile_slug,source_url,source_kind,fetched_at,note) "
                            "values(?,?,?,?,'owner',?,?)",
                            (name, hon, slug, SITE + '/p/' + slug, TODAY, NOTE)).lastrowid
        hit = c.execute('select id from coach_assignments where coach_id=? and team_id=? and tournament_id=? '
                        'and role=?', (cid, team_id, TOUR, ROLE)).fetchone()
        if not hit:
            c.execute("insert into coach_assignments(coach_id,team_id,role,season_id,is_current,source_url,"
                      "source_kind,fetched_at,note,tournament_id) values(?,?,?,?,1,?,'owner',?,?,?)",
                      (cid, team_id, ROLE, SEASON, SITE + '/p/' + slug, TODAY, NOTE, TOUR))
        out.append('%s -> team %d (coach %d)' % (name, team_id, cid))
    c.commit()
    print('giza u18g 5-8 coaches: ' + '; '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
