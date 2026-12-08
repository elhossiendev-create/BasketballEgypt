# -*- coding: utf-8 -*-
"""Insert the seven Cairo zone cubs tables of Friday 11/12/2026 into the DB.
Source: the seven official zone posters, transcribed row by row into
scripts/central/cairo_schedules/*.json (same order as the poster).
Idempotent: keyed on tournament + date + both teams.
Usage: insert_cairo_cubs_2026_12_11.py [--dry]
"""
import json, os, sqlite3, sys, re

DB = '/tmp/central/multi_v3.db'
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'cairo_schedules')
DATE = '2026-12-11'
SEASON, REGION, RULE = 1, 2, 1          # region 2 = القاهرة

EXISTING = {  # key -> (tournament_id, stage_id)
    'u11-girls': (17, 96), 'u12-boys': (18, 97), 'u12-girls': (19, 98),
    'u13-boys': (20, 99), 'u13-girls': (21, 100),
}
NEW = {  # key -> (age_group_id, name_ar)  ; same shape as the Giza festival tournaments
    'u11-boys':       (17, 'مباريات القاهرة تحت 11 (أولاد) - مباريات فقط'),
    'u8-u9-festival': (18, 'مهرجان تحت 8 و9 سنة أولاد وبنات - منطقة القاهرة'),
}
VEN = {
    'الشمس': 17, 'مصر للبترول': 16, 'هليوبوليس': 13, 'وادي دجلة المعادي': 32,
    'دجلة المعادي': 32, 'التجمع هايتس': 40, 'بتروسبورت': 6, 'القاهرة': 11,
    'الغابة': 33, 'م.ش التجمع الأول': 75, 'الزهور': 24, 'الزهور (التجمع)': 24,
    'الجزيرة': 7, 'الجزيره': 7, 'المعادي': 18, 'بلاتينيوم': 31, 'زد': 146,
    'وادي دجلة النخيل': 14, 'الطيران': 9, 'جرين هيلز': 8,
}

def tm(hhmm):
    m = re.match(r'(\d{1,2})[.:](\d{2})\s*(ص|م|ظ)?', hhmm.strip())
    h, mi, suf = int(m.group(1)), int(m.group(2)), m.group(3)
    if suf in ('م', 'ظ') and h < 12: h += 12
    if suf == 'ص' and h == 12: h = 0
    return '%02d:%02d' % (h, mi)

def rows_of(d):
    out, festival = [], d['key'] == 'u8-u9-festival'
    for r in d['rows']:
        if festival:                                    # no, time, court, A, B, boys|girls
            out.append((r[0], tm(r[1]), r[2], r[3], r[4], d['venues'][0]))
        elif len(r) == 6 and str(r[2]).isdigit():        # no, time, court, A, B, venue
            out.append((r[0], tm(r[1]), r[2], r[3], r[4], r[5]))
        elif len(r) == 6 and str(r[5]).isdigit():        # no, time, A, B, venue, court
            out.append((r[0], tm(r[1]), r[5], r[2], r[3], r[4]))
        else:                                           # no, time, A, B, venue
            out.append((r[0], tm(r[1]), None, r[2], r[3], r[4]))
    return out

def main():
    dry = '--dry' in sys.argv
    TMAP = json.load(open(os.path.join(D, '_team_map.json'), encoding='utf-8'))
    TMAP['الداخلية'] = 15
    c = sqlite3.connect(DB)
    ins = skipped = 0
    unmapped, created = [], {}
    for key in ['u11-girls', 'u12-boys', 'u12-girls', 'u13-boys', 'u13-girls', 'u11-boys', 'u8-u9-festival']:
        d = json.load(open(os.path.join(D, key + '.json'), encoding='utf-8'))
        if key in EXISTING:
            tid, sid = EXISTING[key]
        else:
            age, name = NEW[key]
            row = c.execute('select id from tournaments where name_ar=? and region_id=?', (name, REGION)).fetchone()
            if row:
                tid = row[0]
            elif dry:
                tid = 'new'
            else:
                tid = c.execute("""insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,starts_on,status)
                                   values(?,?,?,?,?,?,'active')""", (SEASON, REGION, age, RULE, name, DATE)).lastrowid
            st = None if dry else c.execute('select id from stages where tournament_id=?', (tid,)).fetchone()
            if dry: sid = 'new'
            elif st: sid = st[0]
            else: sid = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,'مباريات',1,0)", (tid,)).lastrowid
            created[key] = (tid, sid)
        for no, t, court, a, b, venue in rows_of(d):
            ta, tb, vid = TMAP.get(a), TMAP.get(b), VEN.get(venue)
            if ta is None or tb is None or vid is None:
                unmapped.append((key, no, a, b, venue)); continue
            court = ('ملعب %s' % court) if court else None
            if dry: continue
            if c.execute("select id from matches where tournament_id=? and match_date=? and match_time=? and team_a_id=? and team_b_id=?",
                         (tid, DATE, t, ta, tb)).fetchone():
                skipped += 1; continue
            c.execute("""insert into matches(tournament_id,stage_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,status,match_no)
                         values(?,?,?,?,?,?,?,?,'scheduled',?)""", (tid, sid, DATE, t, court, vid, ta, tb, no))
            ins += 1
    if not dry: c.commit()
    print('inserted', ins, 'already there', skipped)
    print('new competitions', created)
    for u in unmapped: print('UNMAPPED', u)

main()
