# -*- coding: utf-8 -*-
"""Fill Super League (tournament 132) kick-off times from the federation platform.

Source: /tmp/sl2.json — the platform's own schedule list for competition 50668, captured read-only.
A time is written only when the platform shows a real clock time (12:00 AM means "not announced"
and is skipped) and the platform row matches exactly one DB match on the same date and the same two
teams. Anything ambiguous is reported and left untouched.
Usage: sl_times_from_platform.py [--apply]
"""
import datetime, json, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TID = 132
MAP = {'Ahly Sporting Club': 333, 'Alexandria Sporting Club': 164, 'Army Sporting Club': 2,
       'Canal Sporting Club': 323, 'Damanhour Sporting Club': 237, 'Gezira Sporting Club': 522,
       'Heliopolis Sporting Club': 11, 'Horse Owners Sporting Club': 318, 'Itthad Sporting Club': 332,
       'Olympic Sporting Club': 160, 'Petrojet Sporting Club': 25, 'Shooting Sporting Club': 109,
       'Smouha Sporting Club': 158, 'WE Sporting Club': 31, 'Zamalek Sporting Club': 524,
       'Zohour Sporting Club': 26}


def pdt(s):
    for f in ('%b %d, %Y, %I:%M %p', '%b %d, %Y'):
        try:
            return datetime.datetime.strptime(s.strip(), f)
        except ValueError:
            pass
    return None


def main():
    apply = '--apply' in sys.argv
    src = next((f for f in ('/tmp/sl.json', '/tmp/sl2.json') if __import__('os').path.exists(f)), None)
    if not src:
        raise SystemExit('sl_times: no captured platform file (/tmp/sl.json)')
    raw = json.load(open(src, encoding='utf8'))
    if 'content' in raw:                      # tool --json envelope
        raw = json.loads(raw['content'])
    rows = raw['rows']
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    matches = [dict(r) for r in db.execute(
        "select id, match_date, match_time, team_a_id a, team_b_id b, venue_id, status from matches where tournament_id=?", (TID,))]
    by_key = {}
    for m in matches:
        by_key.setdefault((m['match_date'], frozenset((m['a'], m['b']))), []).append(m)
    filled, ambiguous, skipped = [], [], []
    for r in rows:
        d = pdt(r['dt'])
        a, b = MAP.get(r['home']), MAP.get(r['away'])
        if not d or not a or not b:
            skipped.append((r['dt'], r['home'], r['away'], 'unmapped'))
            continue
        if d.hour == 0 and d.minute == 0:
            continue                                     # 12:00 AM = time not announced
        key = (d.date().isoformat(), frozenset((a, b)))
        cand = by_key.get(key, [])
        if not cand:
            # the platform labels the whole season 2026, so January fixtures show the wrong year;
            # only accept the next calendar year when the same pairing exists there and nowhere else
            nxt = (d.replace(year=d.year + 1).date().isoformat(), frozenset((a, b)))
            alt = by_key.get(nxt, [])
            if len(alt) == 1:
                cand = alt
        if len(cand) != 1:
            ambiguous.append((d.date().isoformat(), r['home'], r['away'], len(cand)))
            continue
        m = cand[0]
        t = d.strftime('%H:%M')
        if (m['match_time'] or '') == t:
            continue
        filled.append((m['id'], m['match_date'], m['match_time'], t))
        if apply:
            db.execute("update matches set match_time=? where id=?", (t, m['id']))
    if apply:
        db.commit()
    print('sl_times: %d time(s) %s, %d ambiguous, %d unmapped' %
          (len(filled), 'written' if apply else 'to write', len(ambiguous), len(skipped)))
    for f in filled[:15]:
        print('  m-%d %s %s -> %s' % f)
    for a in ambiguous[:6]:
        print('  AMBIGUOUS', a)


if __name__ == '__main__':
    main()
