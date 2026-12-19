# -*- coding: utf-8 -*-
"""Import Murtabit-league matches from the federation platform (ebl.web.geniussports.com).

Source file: /tmp/ebl_platform.json — the platform's own schedule list (matchType=ALL), captured
read-only from the embed endpoint; every row carries the platform match id, date, time, teams and
score. Nothing is guessed: a row whose team cannot be mapped is reported and skipped, and an
existing DB match is only updated when the platform's score or time differs.

Usage: import_ebl_murtabit.py --comp men|women [--apply]
"""
import datetime, json, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
SRC = '/tmp/ebl_platform.json'
TID = {'men': 53, 'women': 87}
# platform team name -> DB team id (women: every name maps to an existing team)
WOMEN = {'Ahly Bank Sporting Club': 492, 'Ahly Sporting Club': 494, 'Alexandria Sporting Club': 493,
         'El Sekka Al Hadid Sporting Club': 499, 'Gezira Sporting Club': 496,
         'Gezirat El Ward Sporting Club': 501, 'Heliopolis Sporting Club': 491,
         'Misr Insurance Sporting Club': 495, 'Nasr City Sporting Club': 500,
         'New Giza Sporting Club': 498, 'Olympic Sporting Club': 503, 'Shams Sporting Club': 504,
         'Shooting Sporting Club': 490, 'Smouha Sporting Club': 497, 'Zamalek Sporting Club': 505,
         'Zohour Sporting Club': 502}
MEN_KNOWN = {'Ahly Sporting Club': 333, 'Alexandria Sporting Club': 525, 'Canal Sporting Club': 323,
             'Gezira Sporting Club': 522, 'Horse Owners Sporting Club': 480, 'Itthad Sporting Club': 332,
             'Olympic Sporting Club': 160, 'Petrojet Sporting Club': 25, 'Smouha Sporting Club': 523,
             'Zamalek Sporting Club': 524}
# the six men's teams the owner approved adding (19 Dec 2026): platform name -> (arabic, english, club)
MEN_NEW = {'Damanhour Sporting Club': ('دمنهور', 'Damanhour', 'دمنهور'),
           'Army Sporting Club': ('الجيش', 'Army', 'الجيش'),
           'WE Sporting Club': ('وي', 'WE', 'وي'),
           'Heliopolis Sporting Club': ('هليوبوليس', 'Heliopolis', 'هليوبوليس'),
           'Shooting Sporting Club': ('الصيد', 'El Seid', 'الصيد'),
           'Zohour Sporting Club': ('الزهور', 'Zohour', 'الزهور')}
STAGE_NAME = 'الدوري'


def pdate(s):
    s = (s or '').strip()
    for fmt in ('%b %d, %Y, %I:%M %p', '%b %d, %Y'):
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def ensure_club(db, name_ar):
    row = db.execute("select id from clubs where name_ar = ?", (name_ar,)).fetchone()
    if row:
        return row[0]
    cur = db.execute("insert into clubs(name_ar) values(?)", (name_ar,))
    return cur.lastrowid


def ensure_team(db, name_ar, name_en, club_name):
    row = db.execute("select id from teams where name_ar = ? and squad_label = 'رجال'", (name_ar,)).fetchone()
    if row:
        return row[0], False
    club_id = ensure_club(db, club_name)
    cur = db.execute("insert into teams(club_id, squad_label, name_ar, name_en) values(?,?,?,?)",
                     (club_id, 'رجال', name_ar, name_en))
    return cur.lastrowid, True


def ensure_stage(db, tid):
    row = db.execute("select id from stages where tournament_id = ? and name_ar = ?", (tid, STAGE_NAME)).fetchone()
    if row:
        return row[0], False
    cur = db.execute("""insert into stages(tournament_id, name_ar, ordinal, has_standings, stage_type)
                        values(?,?,?,1,'league')""", (tid, STAGE_NAME, 9))
    return cur.lastrowid, True


def main():
    comp = 'men'
    if '--comp' in sys.argv:
        comp = sys.argv[sys.argv.index('--comp') + 1]
    apply = '--apply' in sys.argv
    rows = json.load(open(SRC, encoding='utf8'))[comp]
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    tid = TID[comp]
    report = {'comp': comp, 'tournament': tid, 'platform_rows': len(rows),
              'inserted': 0, 'updated': 0, 'unchanged': 0, 'skipped': [], 'new_teams': [], 'new_stage': None}
    tmap = dict(WOMEN) if comp == 'women' else dict(MEN_KNOWN)
    if comp == 'men':
        for pname, (ar, en, club) in MEN_NEW.items():
            tid_, created = ensure_team(db, ar, en, club)
            tmap[pname] = tid_
            if created:
                report['new_teams'].append({'id': tid_, 'ar': ar, 'en': en})
    stage_id = None
    if comp == 'men':
        stage_id, created = ensure_stage(db, tid)
        report['new_stage'] = {'id': stage_id, 'name': STAGE_NAME, 'created': created}
    existing = {}
    for m in db.execute("select id, match_date, team_a_id a, team_b_id b, match_time, score_a, score_b, status from matches where tournament_id = ?", (tid,)):
        existing[(m['match_date'], frozenset((m['a'], m['b'])))] = m
    for r in rows:
        dt = pdate(r['dt'])
        a, b = tmap.get(r['home']), tmap.get(r['away'])
        if not dt or not a or not b or r['hs'] is None or r['as'] is None:
            report['skipped'].append({'platform_id': r['id'], 'dt': r['dt'], 'home': r['home'], 'away': r['away'],
                                      'reason': 'unmapped team' if not (a and b) else 'no date or score'})
            continue
        d = dt.date().isoformat()
        t = dt.strftime('%H:%M')
        key = (d, frozenset((a, b)))
        cur = existing.get(key)
        if cur:
            sa, sb = (r['hs'], r['as']) if cur['a'] == a else (r['as'], r['hs'])
            changed = (cur['score_a'] != sa or cur['score_b'] != sb or cur['status'] != 'finished'
                       or (cur['match_time'] or '') != t)
            if changed:
                report['updated'] += 1
                if apply:
                    db.execute("update matches set score_a=?, score_b=?, status='finished', match_time=?, is_walkover=0 where id=?",
                               (sa, sb, t, cur['id']))
            else:
                report['unchanged'] += 1
            continue
        report['inserted'] += 1
        if apply:
            db.execute("""insert into matches(tournament_id, stage_id, match_date, match_time, team_a_id, team_b_id,
                          score_a, score_b, status, is_walkover, notes)
                          values(?,?,?,?,?,?,?,?,'finished',0,?)""",
                       (tid, stage_id, d, t, a, b, r['hs'], r['as'],
                        'من منصة الاتحاد الرسمية ebl.web.geniussports.com — مباراة %s' % r['id']))
    if apply:
        db.commit()
    print(json.dumps(report, ensure_ascii=False)[:2500])


if __name__ == '__main__':
    main()
