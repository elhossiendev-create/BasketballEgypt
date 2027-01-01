# -*- coding: utf-8 -*-
"""نتايج مسح قناة جيزة باسكت زون (٥٨ ماتش من ٦ ديسمبر ٢٠٢٦) — قرار المالك «سجل كله» (١ يناير ٢٠٢٧).

قواعد التنفيذ:
- الماتش اللي **ليه صفحة موجودة** → النتيجة تتسجل في الداتابيز والصفحة تتبني من جديد.
- الساعة 0:00 → نهائية. الساعة وقفت قبل النهاية → النتيجة الظاهرة + ملاحظة على الماتش إنها غير نهائية.
- اللي ملهوش نتيجة → الماتش يفضل مواعيد، مفيش نتيجة.
- اللي ملهوش صفحة → **مفيش صفحة جديدة**، يتكتب في التقرير بس.
- اللي عنده نتيجة مختلفة مسجّلة قبل كده → **مفيش تغيير**، يتحط في قايمة التعارض.
Usage: giza_channel_scan_2027_01_01.py CSV [ROOT] [--apply]
"""
import csv, io, os, re, sqlite3, sys, datetime

CSV = sys.argv[1]
args = [a for a in sys.argv[2:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
MAP = {'18 سنة ناشئين': 38, '20 سنة آنسات': 50, '14 سنة أولاد': 22, '14 سنة بنات': 26,
       '14 سنة ناشئات': 26, 'درجة أولى سيدات': 129, 'درجة أولى رجال': 128}
MON = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
       'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
SYN = {'وادي دجله 2': 'وادي دجله (الجيزه) 2', 'وادي دجله 1': 'وادي دجله (الجيزه) 1'}


def norm(s):
    s = (s or '').strip().translate(DIG).replace('ى', 'ي').replace('أ', 'ا').replace('إ', 'ا').replace('ة', 'ه')
    s = re.sub(r'\s+', ' ', s)
    return SYN.get(s, s)


def iso(datestr):
    m = re.match(r'(\d{1,2})\s+(\S+)', datestr.strip().translate(DIG))
    if not m:
        return None
    mo = MON.get(m.group(2))
    return '%d-%02d-%02d' % (2027 if mo == 1 else 2026, mo, int(m.group(1))) if mo else None


c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = list(csv.DictReader(io.open(CSV, encoding='utf-8-sig')))
rec, nopage, conflict, nores, nomatch, already = [], [], [], [], [], []

for r in rows:
    cat = r['الفئة / البطولة'].split(' - ')[0].strip()
    tid = MAP.get(cat)
    d = iso(r['التاريخ'])
    A, B = [x.strip() for x in r['الماتش (الفريقين)'].split('×')]
    sc = re.match(r'\s*(\d+)\s*[–\-]\s*(\d+)', r['النتيجة كما ظهرت على السكوربورد'].translate(DIG))
    clock = r['الساعة وصلت 0:00'].strip() == 'نعم'
    note = r['حالة السكوربورد / ملاحظة'].strip()
    cands = []
    if tid and d:
        cands = [x for x in c.execute('''select m.id,m.match_date,m.score_a,m.score_b,ta.name_ar na,tb.name_ar nb
                                          from matches m left join teams ta on ta.id=m.team_a_id
                                          left join teams tb on tb.id=m.team_b_id where m.tournament_id=?''', (tid,))
                 if {norm(x['na']), norm(x['nb'])} == {norm(A), norm(B)}]
    exact = [x for x in cands if x['match_date'] == d]
    near = [x for x in cands if x['match_date'] and abs((datetime.date.fromisoformat(x['match_date'])
            - datetime.date.fromisoformat(d)).days) <= 3] if d else []
    cand = (exact or near or [None])[0]
    o = dict(r=r, tid=tid, d=d, A=A, B=B, sc=sc, clock=clock, note=note, cand=cand)
    if not cand:
        nomatch.append(o); continue
    sa, sb = (int(sc.group(1)), int(sc.group(2))) if sc else (None, None)
    if sa is not None and norm(cand['na']) != norm(A):
        sa, sb = sb, sa
    o['sa'], o['sb'] = sa, sb
    has_page = os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % cand['id']))
    if sa is None:
        nores.append((o, has_page)); continue
    if not has_page:
        nopage.append(o); continue
    if cand['score_a'] is not None:
        (already if (cand['score_a'], cand['score_b']) == (sa, sb) else conflict).append((o, cand)); continue
    rec.append(o)

print('rows=%d | record=%d | already-same=%d | conflict=%d | no-page=%d | no-result=%d | no-match=%d'
      % (len(rows), len(rec), len(already), len(conflict), len(nopage), len(nores), len(nomatch)))
for label, lst in (('TO RECORD', rec), ('CONFLICT', [o for o, _ in conflict]), ('NO PAGE', nopage),
                   ('NO RESULT', [o for o, _ in nores]), ('NO MATCH IN DB', nomatch)):
    print('\n--- %s (%d) ---' % (label, len(lst)))
    for o in lst:
        f = o['cand']
        print('  #%s %s %-22s %s × %s | %s | %s' % (o['r']['#'], o['d'], o['r']['الفئة / البطولة'].split(' - ')[0],
              o['A'], o['B'], o['r']['النتيجة كما ظهرت على السكوربورد'].strip() or '—',
              ('m-%d' % f['id']) if f else '—'))

if APPLY:
    n = 0
    for o in rec:
        f = o['cand']
        note = ''
        if not o['clock']:
            note = 'نتيجة غير نهائية — الساعة وقفت عند %s (مسح قناة جيزة باسكت زون ١ يناير ٢٠٢٧)' % (
                o['note'].replace('آخر نتيجة ظاهرة، ', '').replace('آخر نتيجة ظاهرة', '').replace('متبقي ', '').strip() or 'آخر الربع')
        c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?", (o['sa'], o['sb'], f['id']))
        if note:
            cur = c.execute('select notes from matches where id=?', (f['id'],)).fetchone()['notes'] or ''
            if note not in cur:
                c.execute('update matches set notes=? where id=?', ((cur + ' | ' if cur else '') + note, f['id']))
        n += 1
    c.commit()
    print('\nAPPLIED: recorded %d' % n)
c.close()
