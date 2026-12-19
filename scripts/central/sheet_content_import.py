# -*- coding: utf-8 -*-
"""Apply the owner's content sheet to the match database - only rows that pass every check.

The owner edits one Google Sheet from his phone (tab «النتايج»). The nightly build reads it with
`tools google-sheets read-range` and hands the JSON here. Nothing is guessed: a row that is
incomplete, names a match or a team that does not exist, or carries a score that contradicts the
site's rules is skipped and written to the report. Only checked rows touch the database, and only
fields that actually changed are written.

Sheet columns (A..K):
  A رقم الماتش | B المسابقة | C التاريخ | D الوقت | E الفريق الأول | F نتيجته |
  G الفريق الثاني | H نتيجته | I الصالة | J انسحاب (1/0) | K ملاحظة النظام

Usage:
    sheet_content_import.py DUMP.json [--db PATH] [--apply]
DUMP.json is the --json output of `tools google-sheets read-range` (uses .values) or a plain 2D array.
"""
import json
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
REPORT = '/tmp/central/sheet_import_report.txt'
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
TIME_RE = re.compile(r'^(\d{1,2}):(\d{2})$')


def norm(s):
    return re.sub(r'\s+', ' ', (s or '').strip())


def rows_from(path):
    data = json.load(open(path, encoding='utf-8'))
    if isinstance(data, dict):
        vals = data.get('values') or (data.get('ranges') or [{}])[0].get('values') or []
    else:
        vals = data
    return [r for r in vals if any(norm(str(c)) for c in r)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply = '--apply' in sys.argv
    db = DB
    for a in sys.argv[1:]:
        if a.startswith('--db='):
            db = a.split('=', 1)[1]
    if not args:
        print('usage: sheet_content_import.py DUMP.json [--apply]')
        return 2
    rows = rows_from(args[0])
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    report, changes, skipped = [], 0, 0

    for i, r in enumerate(rows, start=2):
        r = list(r) + [''] * (11 - len(r))
        mid, tourn, date, time, ta, sa, tb, sb, venue, wo, _note = [norm(str(c)) for c in r[:11]]
        if not mid and not date and not ta:
            continue                                    # blank row
        why = None
        m = None
        if not mid.isdigit():
            why = 'رقم الماتش مش رقم'
        else:
            m = cur.execute('''SELECT m.*, ta.name_ar a_name, tb.name_ar b_name,
                                      (SELECT name_ar FROM tournaments WHERE id=m.tournament_id) t_name
                               FROM matches m LEFT JOIN teams ta ON ta.id=m.team_a_id
                               LEFT JOIN teams tb ON tb.id=m.team_b_id WHERE m.id=?''', (int(mid),)).fetchone()
            if m is None:
                why = 'رقم الماتش مش موجود على الموقع'
        if not why and ta and ta != norm(m['a_name']):
            why = 'اسم الفريق الأول مش مطابق (%s)' % norm(m['a_name'])
        if not why and tb and tb != norm(m['b_name']):
            why = 'اسم الفريق الثاني مش مطابق (%s)' % norm(m['b_name'])
        if not why and date and not DATE_RE.match(date):
            why = 'التاريخ مش بصيغة YYYY-MM-DD'
        if not why and time:
            mt = TIME_RE.match(time)
            if not mt or int(mt.group(1)) > 23 or int(mt.group(2)) > 59:
                why = 'الوقت مش بنظام 24 ساعة HH:MM'
            else:
                time = '%02d:%02d' % (int(mt.group(1)), int(mt.group(2)))
        s_a = s_b = None
        if not why and (sa or sb):
            if not (sa.isdigit() and sb.isdigit()):
                why = 'نتيجة ناقصة (لازم الرقمين)'
            else:
                s_a, s_b = int(sa), int(sb)
        walk = 1 if wo.strip() in ('1', 'نعم', 'yes') else 0
        if not why and walk and (s_a, s_b) not in ((20, 0), (0, 20)):
            why = 'انسحاب لازم نتيجته 20 و 0'
        vid = None
        if not why and venue:
            v = cur.execute('SELECT id FROM venues WHERE name_ar=?', (venue,)).fetchone()
            if v is None:
                report.append('صف %d (ماتش %s): الصالة «%s» مش موجودة — اتحفظت باقي البيانات' % (i, mid, venue))
            else:
                vid = v['id']
        if why:
            skipped += 1
            report.append('صف %d (ماتش %s): اتخطّى — %s' % (i, mid or '؟', why))
            continue

        sets, vals = [], []
        def put(col, new, old):
            if new is not None and str(new) != str(old if old is not None else ''):
                sets.append('%s=?' % col)
                vals.append(new)
        put('match_date', date or None, m['match_date'])
        put('match_time', time or None, m['match_time'])
        put('venue_id', vid, m['venue_id'])
        if s_a is not None:
            put('score_a', s_a, m['score_a'])
            put('score_b', s_b, m['score_b'])
            put('status', 'finished', m['status'])
            put('result_missing', 0, m['result_missing'])
            put('is_walkover', walk, m['is_walkover'])
        if not sets:
            continue
        changes += 1
        report.append('صف %d (ماتش %s): %s' % (i, mid, ', '.join(s.split('=')[0] for s in sets)))
        if apply:
            cur.execute('UPDATE matches SET %s, version=version+1 WHERE id=?' % ', '.join(sets), vals + [int(mid)])

    if apply:
        con.commit()
    con.close()
    head = 'sheet_content_import: %d صف متغيّر، %d صف اتخطّى%s' % (
        changes, skipped, '' if apply else ' (تجربة بدون حفظ)')
    open(REPORT, 'w', encoding='utf-8').write(head + '\n' + '\n'.join(report) + '\n')
    print(head)
    for line in report[:40]:
        print(' ', line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
