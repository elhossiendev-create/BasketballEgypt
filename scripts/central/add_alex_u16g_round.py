# -*- coding: utf-8 -*-
"""ماتشات منطقة الإسكندرية — ١٦ سنة ناشئات — اليوم اللي في بوستر «الخميس ١٢/١٢/٢٠٢٦».

البوستر وصل من المستخدم عبر Main في ١٧ ديسمبر ٢٠٢٦ (صفحتين، ٨ ماتشات).
التاريخ في البوستر متعارض (١٢/١٢/٢٠٢٦ سبت مش خميس)، والمواعيد مكتوبة من غير ص/م،
فالسكربت ده بياخد التاريخ ونظام الوقت من سطر الأوامر — مفيش أي تخمين جواه.

Usage:
  add_alex_u16g_round.py ROOT --date 2026-12-17 --pm        (٥ و٦ و٨ مساءً)
  add_alex_u16g_round.py ROOT --date 2026-12-12 --am        (٥ و٦ و٨ صباحاً)
  add_alex_u16g_round.py ROOT --dry-run                     (يعرض بس، من غير كتابة)
Idempotent: الماتش اللي موجود بنفس اليوم والفريقين مش بيتكرر.
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TID = 8          # بطولة الإسكندرية ناشئات تحت 16 سنة
STAGE = None     # بيتحدد تحت: «مرحلة ١٦ سنة ناشئات» زي ما البوستر مكتوب بالحرف
SRC = ('بوستر منطقة الإسكندرية الرسمي — مرحلة ١٦ سنة ناشئات «الخميس ١٢/١٢/٢٠٢٦» '
       '(وصله المستخدم عبر Main ١٧ ديسمبر ٢٠٢٦). ')

V_GRIN = 184     # صالة جرين بلازا
V_SMOUHA = 157   # صالة سموحة
V_OLY = 186      # المركز الأوليمبي — الإسكندرية
V_VICT = 185     # كلية فيكتوريا
V_SPORT = 159    # صالة سبورتنج
V_NASR = 187     # م.ش النصر امبروزو

# (team_a = الفريق على يمين البوستر, team_b = على الشمال, الوقت كما في البوستر, الملعب)
FIX = [
    ('الليثي', 'المنتصر أ', '05:00', V_GRIN),
    ('النوبي العام', 'سبورتنج', '06:00', V_SMOUHA),
    ('الجيش', 'الاتحاد', '06:00', V_OLY),
    ('المنتصر ب', 'وادي دجلة', '06:00', V_VICT),
    ('الأوليمبي ب', 'الاتحاد ب', '06:00', V_NASR),
    ('الجيش أ', 'سموحة أ', '08:00', V_OLY),
    ('سبورتنج أ', 'الاتحاد أ', '08:00', V_SPORT),
    ('النوبي العام', 'سان مارك أ', '08:00', V_SMOUHA),
]
# أسماء البوستر المختصرة -> الاسم في الداتابيز (None = محتاج تأكيد، مش هيتم تخمينه)
TEAM = {
    'الليثي': 649, 'المنتصر أ': 50, 'المنتصر ب': 48, 'النوبي العام': 34,
    'سان مارك أ': 46, 'الأوليمبي ب': 108, 'الاتحاد ب': 35,
    'الجيش أ': 38, 'سموحة أ': 39, 'سبورتنج أ': 33, 'الاتحاد أ': 44,
    'وادي دجلة': 45,
    'سبورتنج': None,   # البوستر كتب «سبورتنج» من غير حرف — أ ولا ب؟
    'الجيش': None,     # أ ولا ب؟
    'الاتحاد': None,   # أ ولا ب؟
}

args = sys.argv[1:]
ROOT = args[0] if args and not args[0].startswith('--') else '/tmp/gm'
dry = '--dry-run' in args
date = None
for i, a in enumerate(args):
    if a == '--date' and i + 1 < len(args):
        date = args[i + 1]
pm = '--pm' in args
am = '--am' in args
if not dry and (not date or pm == am):
    sys.exit('لازم --date مع واحد من --pm أو --am (أو --dry-run)')

db = sqlite3.connect(DB)
db.execute('PRAGMA foreign_keys=ON')
_r = db.execute("SELECT id FROM stages WHERE tournament_id=? AND name_ar='مرحلة ١٦ سنة ناشئات'", (TID,)).fetchone()
if not _r:
    sys.exit('مفيش مرحلة باسم «مرحلة ١٦ سنة ناشئات» — لازم تتعمل الأول')
STAGE = _r[0]


def tname(tid):
    r = db.execute('SELECT name_ar FROM teams WHERE id=?', (tid,)).fetchone()
    return r[0] if r else None


def resolve(name):
    if TEAM.get(name):
        return TEAM[name]
    # مطابقة بالاسم الكامل في نفس البطولة
    rows = db.execute("""SELECT DISTINCT t.id, t.name_ar FROM teams t JOIN matches m
                         ON (m.team_a_id=t.id OR m.team_b_id=t.id)
                         WHERE m.tournament_id=? AND t.name_ar=?""", (TID, name)).fetchall()
    return rows[0][0] if len(rows) == 1 else None


plan, missing = [], []
for a, b, tm, ven in FIX:
    hh = int(tm.split(':')[0])
    time24 = '%02d:%s' % (hh + 12 if pm else hh, tm.split(':')[1])
    ta, tb = resolve(a), resolve(b)
    if not ta or not tb:
        missing.append((a, b, tname(ta) if ta else None, tname(tb) if tb else None))
        continue
    plan.append((ta, tb, time24, ven))

print('date=%s pm=%s -> %d ماتش جاهز، %d محتاج تأكيد فريق' % (date, pm, len(plan), len(missing)))
for ta, tb, t, ven in plan:
    print('  %s | %s × %s | ملعب %s' % (t, tname(ta), tname(tb), ven))
for m in missing:
    print('  محتاج تأكيد: %s × %s' % (m[0], m[1]))

if dry or missing:
    if missing:
        print('مش هيتكتب أي حاجة لحد ما الفرق تتأكد.')
    sys.exit(0)

ins = []
for ta, tb, t, ven in plan:
    ex = db.execute("""SELECT id FROM matches WHERE tournament_id=? AND match_date=?
                       AND min(team_a_id,team_b_id)=? AND max(team_a_id,team_b_id)=?""",
                    (TID, date, min(ta, tb), max(ta, tb))).fetchone()
    if ex:
        print('  موجود بالفعل:', ex[0]); continue
    cur = db.execute("""INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
        team_a_id,team_b_id,status,is_walkover,result_missing,round_no,notes,sheet_verified)
        VALUES(?,?,NULL,?,?,?,?,?,'scheduled',0,0,NULL,?,1)""",
                     (TID, STAGE, date, t, ven, ta, tb, SRC + 'المواعيد زي ما هي على البوستر، مفيش نتايج.'))
    ins.append(cur.lastrowid)
db.commit()
print('اتضاف:', ins)
