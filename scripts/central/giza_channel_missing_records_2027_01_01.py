# -*- coding: utf-8 -*-
"""جيزة — تسجيل الـ١٨ ماتش اللي مش موجودين في الداتابيز خالص + الـ٢ مواعيد بدون نتيجة.

قرار المالك عبر Main (١ يناير ٤:١٤ م، تليجرام 333284339): الكشف يكسب، والـ١٨ يتسجلوا نتايج بس
من غير أي صفحات جديدة. اللي الساعة وقفت عنده قبل النهاية → النتيجة الظاهرة + ملاحظة إنها غير نهائية.
اللي ملهوش نتيجة → سجل موعد بس.
idempotent: بيتأكد إن (بطولة + تاريخ + نفس الفريقين) مش موجود قبل الإضافة.
Usage: giza_channel_missing_records_2027_01_01.py CSV [--apply]
"""
import csv, io, re, sqlite3, sys

CSV = sys.argv[1]
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
IDS = [3, 4, 7, 8, 11, 12, 30, 37, 38, 44, 45, 46, 47, 48, 52, 53, 54, 55]
MAP = {'18 سنة ناشئين': (38, 313), '20 سنة آنسات': (50, 326), '14 سنة أولاد': (22, 234),
       '14 سنة بنات': (26, 271), '14 سنة ناشئات': (26, 271), 'درجة أولى سيدات': (129, 263),
       'درجة أولى رجال': (128, 264)}
MON = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
       'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def norm(s):
    s = (s or '').strip().translate(DIG).replace('ى', 'ي').replace('أ', 'ا').replace('إ', 'ا').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s)


c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
TEAMS = {}
for r in c.execute('select id,name_ar from teams'):
    TEAMS.setdefault(norm(r['name_ar']), []).append(r['id'])


def team_id(name):
    v = TEAMS.get(norm(name))
    return v[0] if v and len(v) == 1 else (v[0] if v else None)


rows = {int(r['#']): r for r in csv.DictReader(io.open(CSV, encoding='utf-8-sig'))}
added = 0
for n in IDS:
    r = rows[n]
    cat = r['الفئة / البطولة'].split(' - ')[0].strip()
    tid, stid = MAP[cat]
    dm = re.match(r'(\d{1,2})\s+(\S+)', r['التاريخ'].strip().translate(DIG))
    mo = MON[dm.group(2)]
    d = '%d-%02d-%02d' % (2027 if mo == 1 else 2026, mo, int(dm.group(1)))
    A, B = [x.strip() for x in r['الماتش (الفريقين)'].split('×')]
    ia, ib = team_id(A), team_id(B)
    sc = re.match(r'\s*(\d+)\s*[–\-]\s*(\d+)', r['النتيجة كما ظهرت على السكوربورد'].translate(DIG))
    clock = r['الساعة وصلت 0:00'].strip() == 'نعم'
    if not ia or not ib:
        print('#%d SKIP team not found: %s / %s' % (n, A, B)); continue
    ex = c.execute('''select id from matches where tournament_id=? and match_date=? and
                      ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''', (tid, d, ia, ib, ib, ia)).fetchone()
    if ex:
        print('#%d exists m-%d' % (n, ex['id'])); continue
    sa = sb = None
    note = None
    if sc:
        sa, sb = int(sc.group(1)), int(sc.group(2))
        if not clock:
            note = 'نتيجة غير نهائية — الساعة وقفت عند %s (مسح قناة جيزة باسكت زون ١ يناير ٢٠٢٧)' % (
                r['حالة السكوربورد / ملاحظة'].replace('آخر نتيجة ظاهرة، ', '').replace('متبقي ', '').strip())
    print('#%d t%d %s %s × %s %s%s' % (n, tid, d, A, B, ('%d–%d' % (sa, sb)) if sa is not None else 'بدون نتيجة',
                                        '' if clock or not sc else ' [غير نهائية]'))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,score_a,score_b,status,notes)
                     values(?,?,?,?,?,?,?,?,?)''', (tid, stid, d, ia, ib, sa, sb, 'finished' if sa is not None else 'scheduled', note))
        added += 1
if APPLY:
    c.commit()
    print('ADDED', added)
c.close()
