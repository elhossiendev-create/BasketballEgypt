# -*- coding: utf-8 -*-
"""مدربو تحديد المراكز ١–٤ — ناشئات ١٨ وشابات ٢٠ منطقة الجيزة (٢٦/٢٧).

Names exactly as the owner sent them (via Main, 27 Dec 2026):
  U18 (tournament 42): صيد الدقي (أ) خالد المهدي · نيو جيزة (أ) إبراهيم عظيمة ·
                       البنك الأهلي (أ) أحمد ميسرة · الزمالك ياسر عبدالعاطي
  U20 (tournament 50): صيد الدقي ماجد سلامة + أحمد مجدي · نيو جيزة مازن ·
                       ٦ أكتوبر علاء شاهين · الزمالك أحمد جاميكا

Rules applied: «كابتن» never stands in front of a bare first name, so the U20 New Giza coach the
owner sent as «مازن» alone is not registered until a full name arrives. صيد الدقي (أ) was not yet
registered to the U18 tournament, so the existing team row is linked to it (no new team is created).

Idempotent. Usage: giza_u18_u20_14_coaches_2026_12_27.py
"""
import datetime
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
SEASON, ROLE = 1, 'مدير فني'
TODAY = datetime.date.today().isoformat()
SITE = 'https://egybasketball.com'
NOTE = 'المالك عبر Main — ٢٧ ديسمبر ٢٠٢٦ (مدربو تحديد المراكز ١–٤، منطقة الجيزة)'

# (tournament, team_id, name, slug)
COACHES = [
    (42, 208, 'خالد المهدي', 'coach-khaled-el-mahdi'),
    (42, 238, 'إبراهيم عظيمة', 'coach-ibrahim-azima'),
    (42, 285, 'أحمد ميسرة', 'coach-ahmed-mesra'),
    (42, 209, 'ياسر عبدالعاطي', 'coach-yasser-abdelaty'),
    (50, 289, 'ماجد سلامة', 'coach-maged-salama'),
    (50, 289, 'أحمد مجدي', 'coach-ahmed-magdy'),
    (50, 207, 'علاء شاهين', 'coach-alaa-shaheen'),
    (50, 209, 'أحمد جاميكا', 'coach-ahmed-gamica'),
]
LINK_TEAM = (42, 208)      # صيد الدقي (أ) was missing from the U18 tournament entry list


def main():
    c = sqlite3.connect(DB)
    c.execute('insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)', LINK_TEAM)
    out = []
    for tour, team_id, name, slug in COACHES:
        row = c.execute('select id from coaches where name=?', (name,)).fetchone()
        if row:
            cid = row[0]
            c.execute("update coaches set honorific='كابتن', profile_slug=?, source_kind='owner', fetched_at=?, "
                      "note=? where id=?", (slug + '.html', TODAY, NOTE, cid))
        else:
            cid = c.execute("insert into coaches(name,honorific,profile_slug,source_url,source_kind,fetched_at,note) "
                            "values(?,'كابتن',?,?,'owner',?,?)",
                            (name, slug + '.html', SITE + '/p/' + slug + '.html', TODAY, NOTE)).lastrowid
        hit = c.execute('select id from coach_assignments where coach_id=? and team_id=? and tournament_id=? '
                        'and role=?', (cid, team_id, tour, ROLE)).fetchone()
        if not hit:
            c.execute("insert into coach_assignments(coach_id,team_id,role,season_id,is_current,source_url,"
                      "source_kind,fetched_at,note,tournament_id) values(?,?,?,?,1,?,'owner',?,?,?)",
                      (cid, team_id, ROLE, SEASON, SITE + '/p/' + slug + '.html', TODAY, NOTE, tour))
        out.append('%s -> t%d/team %d' % (name, tour, team_id))
    c.commit()
    print('giza 1-4 coaches: ' + '; '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
