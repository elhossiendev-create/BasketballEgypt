# -*- coding: utf-8 -*-
"""U17 girls — «نهائي دوري النخبة» 2026/27: the three fixtures that do not involve «جدلة النخيل».

Source: the official EBF sheet the owner sent (via Main, 28 Dec 2026 01:06):
  «تعليمات وجداول مسابقة ١٧ سنة ناشئات — الموسم الرياضي ٢٠٢٦/٢٠٢٧ — نهائي دوري النخبة»
  Teams by the sheet's order 1-4: جدلة النخيل · مدينة نصر (ب) · جرين هيلز (أ) · هليوبوليس الشروق.
  Venue: صالة نادي جامعة حلوان السابقة.
  Mon 28/12/2026 16:00  جدلة النخيل × هليوبوليس الشروق   | مدينة نصر (ب) × جرين هيلز (أ)
  Tue 29/12/2026 16:00  جدلة النخيل × جرين هيلز (أ)        | هليوبوليس الشروق × مدينة نصر (ب)
  Wed 30/12/2026 10:30  جرين هيلز (أ) × هليوبوليس الشروق   | 16:00 جدلة النخيل × مدينة نصر (ب)

«جدلة النخيل» on the sheet is «وادي دجلة النخيل» (team 14) — confirmed by the owner via Main 28 Dec 2026.
No results are recorded: the sheet is a schedule only.

Idempotent: every insert is looked up first.
Usage: u17g_elite_final_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
REGION = 2          # القاهرة
SEASON = 1
SCORING = 1
TOUR_NAME = 'دوري النخبة — ناشئات تحت ١٦ سنة'  # owner corrected 17 -> U16 on 28 Dec 2026
STAGE_NAME = 'نهائي دوري النخبة'
VENUE_NAME = 'صالة نادي جامعة حلوان السابقة'
MADINAT_B, GREEN_A, HELIO_SHOROUK = 144, 73, 58
DEGLA_NAKHIL = 14  # «جدلة النخيل» on the sheet = وادي دجلة النخيل (owner via Main, 28 Dec 2026)
FIXTURES = [
    ('2026-12-28', '16:00', DEGLA_NAKHIL, HELIO_SHOROUK),
    ('2026-12-28', '16:00', MADINAT_B, GREEN_A),
    ('2026-12-29', '16:00', DEGLA_NAKHIL, GREEN_A),
    ('2026-12-29', '16:00', HELIO_SHOROUK, MADINAT_B),
    ('2026-12-30', '10:30', GREEN_A, HELIO_SHOROUK),
    ('2026-12-30', '16:00', DEGLA_NAKHIL, MADINAT_B),
]
NOTE = ('الجدول: كشف الاتحاد المصري الرسمي «تعليمات وجداول مسابقة ١٧ سنة ناشئات — نهائي دوري النخبة ٢٠٢٦/٢٠٢٧» '
        '(وصل من المالك ٢٨ ديسمبر ٢٠٢٦). من غير نتيجة — الكشف جدول بس.')


def main():
    c = sqlite3.connect(DB)
    ag = c.execute("select id from age_groups where code='u16-girls'").fetchone()
    assert ag, 'u16-girls age group missing'
    agid = ag[0]
    t = c.execute("select id from tournaments where name_ar=?", (TOUR_NAME,)).fetchone()
    if t:
        tid = t[0]
    else:
        tid = c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) "
                        "values(?,?,?,?,?,'active')", (SEASON, REGION, agid, SCORING, TOUR_NAME)).lastrowid
    s = c.execute("select id from stages where tournament_id=? and name_ar=?", (tid, STAGE_NAME)).fetchone()
    if s:
        sid = s[0]
    else:
        sid = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) "
                        "values(?,?,1,1,'league')", (tid, STAGE_NAME)).lastrowid
    v = c.execute("select id from venues where name_ar=?", (VENUE_NAME,)).fetchone()
    if v:
        vid = v[0]
    else:
        vid = c.execute("insert into venues(name_ar,region_id) values(?,?)", (VENUE_NAME, REGION)).lastrowid
    added = []
    for d, tm, a, b in FIXTURES:
        row = c.execute('select id from matches where stage_id=? and match_date=? and team_a_id=? and team_b_id=?',
                        (sid, d, a, b)).fetchone()
        if row:
            # البوستر الرسمي للمنطقة أحدث من الكشف: الكشف بيملأ الناقص بس ومش بيرجّع
            # الميعاد/الصالة/الحالة اللي اتحددت من البوستر أو من نتيجة اتسجلت.
            c.execute('update matches set match_time=coalesce(match_time,?), venue_id=coalesce(venue_id,?), '
                      'status=coalesce(nullif(status,\'\'),?), notes=coalesce(notes,?) where id=?',
                      (tm, vid, 'scheduled', NOTE, row[0]))
            added.append('kept %d' % row[0])
            continue
        mid = c.execute('insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,'
                        'team_b_id,status,notes) values(?,?,?,?,?,?,?,?,?)',
                        (tid, sid, d, tm, vid, a, b, 'scheduled', NOTE)).lastrowid
        added.append('new %d' % mid)
    c.commit()
    print('u17 girls elite: tournament %d stage %d venue %d age_group %d -> %s' % (tid, sid, vid, agid, ', '.join(added)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
