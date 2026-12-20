# -*- coding: utf-8 -*-
"""Import the U16 boys Murtabit results (owner CSV, 20 Dec 2026) into tournament 54.

Source: /downloads/u16_murtabit_2026-27-148b9a48.csv — one row per fixture with the round, the
date, the two teams, the U16 result and the men's result. Both score columns are written
«الفائز أولا» (winner first), so the winner's name decides which side owns the big number; the
team order stays exactly as the source has it. A row with no U16 result is stored with no score
(status finished, scores NULL) — it is never deleted and no placeholder text is written.
The men's column is only a cross-check: tournament 53 is the reference (the federation platform),
so a difference is reported, not applied.
Usage: import_u16_boys_murtabit.py [--apply]
"""
import csv, datetime, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
SRC = '/downloads/u16_murtabit_2026-27-148b9a48.csv'
TID = 54
APPLY = '--apply' in sys.argv
AR_M = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'مايو': 5, 'يونيو': 6,
        'يوليو': 7, 'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
TEAMS = {'الأهلي': 1, 'أصحاب الجياد': 318, 'الاتحاد السكندري': 161, 'الصيد': 109, 'بتروجت': 25,
         'القناة': 323, 'سبورتنج': 164, 'ألعاب دمنهور': 237, 'الزمالك': 209, 'الجزيرة': 6,
         'الأوليمبي': 160, 'طلائع الجيش': 2, 'هليوبوليس': 11, 'المصرية للاتصالات': 22,
         'الزهور': 26, 'سموحة': 158}
# tournament 54 uses the general club rows; tournament 53 (men) uses its own men's rows
MEN_ID = {1: 333, 318: 318, 161: 332, 109: 655, 25: 25, 323: 323, 164: 525, 237: 651,
          209: 524, 6: 522, 160: 160, 2: 652, 11: 654, 22: 653, 26: 656, 158: 523}
STAGE_OF = [('التمهيدي', 'الدور التمهيدي'), ('الأفضلية', 'مباريات الأفضلية'),
            ('ربع النهائي', 'دور الثمانية'), ('نصف النهائي', 'قبل النهائي'),
            ('النهائي', 'الدور النهائي'), ('المركز الثالث', 'تحديد المراكز')]
NEW_STAGES = [('الدور التمهيدي', 1), ('مباريات الأفضلية', 2), ('دور الثمانية', 3), ('قبل النهائي', 4)]


def pdate(s):
    s = (s or '').strip()
    m = re.match(r'^(\d+)(?:/(\d+))?\s+(\S+)\s+(\d{4})$', s)
    if not m:
        return None, None
    d1 = int(m.group(1)); d2 = int(m.group(2)) if m.group(2) else None
    mo = AR_M.get(m.group(3)); y = int(m.group(4))
    if not mo:
        return None, None
    return datetime.date(y, mo, d1), (datetime.date(y, mo, d2) if d2 else None)


def pscore(s, team_a, team_b):
    """'الأهلي 82-44' -> (a, b) with the winner's name deciding the side; None when absent."""
    s = (s or '').strip()
    m = re.match(r'^(.*?)\s*(\d+)\s*[-–]\s*(\d+)\s*$', s)
    if not m:
        return None
    who, x, y = m.group(1).strip(), int(m.group(2)), int(m.group(3))
    if who in (team_a, team_b):
        winner = who
    elif who and (who in team_a or team_a in who):
        winner = team_a
    elif who and (who in team_b or team_b in who):
        winner = team_b
    else:
        return 'unmatched-winner:' + who
    hi, lo = max(x, y), min(x, y)
    return (hi, lo) if winner == team_a else (lo, hi)


def stage_name(label):
    for key, name in STAGE_OF:
        if key in label:
            return name
    return None


rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
t53 = {}
for r in db.execute("select id, match_date, team_a_id a, team_b_id b, score_a, score_b from matches where tournament_id=53"):
    t53.setdefault(frozenset((r['a'], r['b'])), []).append(dict(r))


def men_row(a, b, day):
    best = None
    for r in t53.get(frozenset((a, b)), []):
        gap = abs((datetime.date.fromisoformat(r['match_date']) - day).days)
        if gap <= 2 and (best is None or gap < best[0]):
            best = (gap, r)
    return best[1] if best else None

plan, conflicts, skipped = [], [], []
for i, r in enumerate(rows, 1):
    a_name, b_name = r['الفريق أ'].strip(), r['الفريق ب'].strip()
    a, b = TEAMS.get(a_name), TEAMS.get(b_name)
    st = stage_name(r['المرحلة'])
    if not a or not b or not st:
        skipped.append((i, a_name, b_name, r['المرحلة'], 'unmapped team or round')); continue
    d1, d2 = pdate(r['التاريخ'])
    u16 = pscore(r['نتيجة تحت 16 (الفائز أولا)'], a_name, b_name)
    if isinstance(u16, str):
        skipped.append((i, a_name, b_name, 'winner not matched: ' + u16)); continue
    # a range like 17/18 October: take the men's date for the same fixture when the platform has one
    date = d1
    men = men_row(MEN_ID.get(a, a), MEN_ID.get(b, b), date)
    if d2 and men and men['match_date'][:7] == d1.strftime('%Y-%m'):
        date = datetime.date.fromisoformat(men['match_date'])
    # men's cross-check
    m_score = pscore(r['نتيجة الرجال (الفائز أولا)'], a_name, b_name)
    if isinstance(m_score, tuple) and men and men['score_a'] is not None:
        if men['a'] == MEN_ID.get(a, a):
            db_pair = (men['score_a'], men['score_b'])
        else:
            db_pair = (men['score_b'], men['score_a'])
        if db_pair != m_score:
            conflicts.append((i, a_name, b_name, men['match_date'], m_score, db_pair))
    plan.append(dict(row=i, stage=st, date=date.isoformat(), a=a, b=b, u16=u16,
                     label=r['المرحلة'], note=(r['ملاحظات'] or '')[:80]))

print('rows', len(rows), '| planned', len(plan), '| skipped', len(skipped))
from collections import Counter
print('per round:', Counter(p['stage'] for p in plan))
print('with U16 result:', sum(1 for p in plan if p['u16']), '| without:', sum(1 for p in plan if not p['u16']))
for s in skipped:
    print('  SKIP', s)
print('men conflicts (platform kept):', len(conflicts))
for c in conflicts:
    print('   row %d %s × %s (%s): csv %s vs db %s' % c)

if APPLY:
    ids = {}
    for name, ordinal in NEW_STAGES:
        row = db.execute("select id from stages where tournament_id=? and name_ar=?", (TID, name)).fetchone()
        ids[name] = row[0] if row else db.execute(
            "insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,0,'league')",
            (TID, name, ordinal)).lastrowid
    db.execute("update stages set name_ar='الدور النهائي', ordinal=5 where tournament_id=? and id=124", (TID,))
    db.execute("update stages set ordinal=6 where tournament_id=? and id=175", (TID,))
    ids['الدور النهائي'] = 124
    ids['تحديد المراكز'] = 175
    ins = upd = 0
    for p in plan:
        ex = db.execute("""select id, team_a_id a, score_a, score_b from matches
                           where tournament_id=? and match_date=? and
                           ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                        (TID, p['date'], p['a'], p['b'], p['b'], p['a'])).fetchone()
        sa, sb = p['u16'] if p['u16'] else (None, None)
        if ex:
            if ex['a'] != p['a']:
                sa, sb = sb, sa
            db.execute("update matches set stage_id=?, score_a=?, score_b=?, status='finished', result_missing=? where id=?",
                       (ids[p['stage']], sa, sb, 0 if p['u16'] else 1, ex['id']))
            upd += 1
        else:
            db.execute("""insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,
                          score_a,score_b,status,is_walkover,result_missing,notes)
                          values(?,?,?,?,?,?,?,'finished',0,?,?)""",
                       (TID, ids[p['stage']], p['date'], p['a'], p['b'], sa, sb,
                        0 if p['u16'] else 1,
                        'نتايج تحت 16 بنين — ملف المصادر الرسمي (%s)' % p['label']))
            ins += 1
    db.commit()
    print('applied: inserted %d, updated %d' % (ins, upd))
    for r in db.execute("""select s.ordinal, s.name_ar, count(m.id), sum(case when m.score_a is null then 1 else 0 end)
                           from stages s left join matches m on m.stage_id=s.id where s.tournament_id=?
                           group by s.id order by s.ordinal""", (TID,)):
        print('   %d %s: %d matches (%d without score)' % (r[0], r[1], r[2], r[3]))
