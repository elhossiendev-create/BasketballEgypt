# -*- coding: utf-8 -*-
"""Cairo zone 3/12/2026 knockout results from the zone's own posters:
U16 girls quarter-finals, U16 boys semi-finals, U18 girls semi-finals.
Ambiguous squads are left out on purpose (see AMBIG below).
Idempotent. Usage: add_cairo_dec3_ko.py [--dry]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
DRY = '--dry' in sys.argv
DATE = '2026-12-03'
NOTE = 'المصدر: بوستر منطقة القاهرة لكرة السلة 3 ديسمبر 2026'

c = sqlite3.connect(DB)


def nid(t):
    return c.execute('select coalesce(max(id),0)+1 from %s' % t).fetchone()[0]


def stage(tid, name):
    r = c.execute('select id from stages where tournament_id=? and name_ar=?', (tid, name)).fetchone()
    if r:
        return r[0], False
    i = nid('stages')
    if not DRY:
        c.execute("""insert into stages(id,tournament_id,name_ar,ordinal,has_standings,stage_type)
                     values(?,?,?,?,0,'knockout')""",
                  (i, tid, name, c.execute('select coalesce(max(ordinal),0)+1 from stages where tournament_id=?', (tid,)).fetchone()[0]))
    return i, True


def team_id(tid, name):
    r = c.execute("""select t.id from tournament_teams tt join teams t on t.id=tt.team_id
                     where tt.tournament_id=? and t.name_ar=?""", (tid, name)).fetchone()
    if not r:
        raise SystemExit('team not registered in tournament %s: %s' % (tid, name))
    return r[0]


def venue(nm):
    if not nm:
        return None
    r = c.execute('select id from venues where name_ar=?', (nm,)).fetchone()
    return r[0] if r else None


# (tournament, stage name, [(team_a, score_a, team_b, score_b, time, venue)], note)
PLAN = [
    (7, 'ربع نهائي النخبة', [
        ('مدينة نصر (ب)', 34, 'بتروسبورت (ب)', 25, '19:30', 'الشمس'),
        ('م.ش.الجزيرة', 61, 'الطيران (ب)', 36, '18:00', 'مدينة نصر'),
    ], 'ربع نهائي دوري النخبة، ناشئات تحت 16'),
    (5, 'قبل نهائي النخبة', [
        ('م.ش.الجزيرة', 56, 'المصرية للاتصالات (ب)', 46, '18:00', None),
        ('الزهور (ب)', 54, 'التجمع هايتس', 45, '19:30', None),
        ('رويال', 42, 'طلائع الجيش (ب)', 52, '18:00', 'م.ش.الجزيرة'),
        ('وادي دجلة شيراتون', 20, 'هليوبوليس الشروق', 30, '19:30', 'م.ش.الجزيرة'),
    ], 'قبل نهائي دوري النخبة، ناشئين تحت 16 (البوستر: الملعب دجلة فيرالون)'),
    (11, None, [
        ('الزهور', 51, 'مصر للبترول', 58, '18:00', 'مصر للبترول'),
        ('مصر للتامين', 66, 'مدينة نصر', 69, '19:30', 'مصر للبترول'),
        ('هليوبوليس', 47, 'الشمس', 34, '18:00', 'الشمس'),
        ('الاهلي', 60, 'الجزيرة', 55, '19:30', None),
    ], 'قبل نهائي، ناشئات تحت 18'),
]

AMBIG = [
    ('ناشئات تحت 16 — ربع نهائي', 'المعادي (ب) 49 - 33 مايو 15', 'البوستر كتب "مايو 15" بدون (أ)/(ب)، والاتنين مسجلين في البطولة'),
    ('ناشئات تحت 16 — ربع نهائي', 'وليلا/رويال 51 - 52 المقاولون العرب', 'البوستر كتب "رويال" و"المقاولون العرب" بدون تحديد الفريق (أ)/(ب)'),
]

for tid, sname, games, note in PLAN:
    if sname is None:
        sid = None
        print('t%-3d existing fixtures only (no new stage)' % tid)
    else:
        sid, snew = stage(tid, sname)
        print('t%-3d stage %-3d %-22s %s' % (tid, sid, sname, 'new' if snew else 'existing'))
    for a, sa, b, sb, tm, vn in games:
        ia, ib = team_id(tid, a), team_id(tid, b)
        ex = c.execute("""select id,score_a,score_b,status from matches where tournament_id=? and match_date=?
                          and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                       (tid, DATE, ia, ib, ib, ia)).fetchone()
        if ex:
            print('   exists m%d %s %d-%d %s (%s)' % (ex[0], a, ex[1] or 0, ex[2] or 0, b, ex[3]))
            if (ex[1], ex[2], ex[3]) != (sa, sb, 'finished'):
                if not DRY:
                    c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?", (sa, sb, ex[0]))
                print('   -> %d-%d finished' % (sa, sb))
            continue
        if sid is None:
            print('   MISSING FIXTURE: %s vs %s' % (a, b))
            continue
        mid = nid('matches')
        if not DRY:
            c.execute("""insert into matches(id,tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,
                         score_a,score_b,status,is_walkover,notes) values(?,?,?,?,?,?,?,?,?,?,'finished',0,?)""",
                      (mid, tid, sid, DATE, tm, venue(vn), ia, ib, sa, sb, '%s — %s' % (note, NOTE)))
        print('   new m%d %s %d-%d %s %s' % (mid, a, sa, sb, b, tm))

if not DRY:
    c.commit()

print()
print('LEFT OUT (ambiguous squads, ask before recording):')
for r in AMBIG:
    print('  -', r[0], '|', r[1], '|', r[2])
print('DRY' if DRY else 'COMMITTED')
