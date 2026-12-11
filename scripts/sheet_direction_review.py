# -*- coding: utf-8 -*-
"""مراجعة اتجاه نتايج الشيت — قراءة بس، مفيش كتابة في الداتابيز.

لكل صف في الشيت فيه نتيجة، بيحدد صاحب الأرض من عمود الملعب:
  - الملعب بيخص الفريق الأول (عمود C)  => الاتجاه مطابق للاستيراد الحالي (s1->C)
  - الملعب بيخص الفريق التاني (عمود D) => الاتجاه معكوس (s1->D، s2->C)
  - الملعب مش بيحدد أي من الفريقين   => اتجاه غير مؤكد => قايمة «محتاج مراجعة»

الاستخدام:
    python3 scripts/sheet_direction_review.py            # ملخص + أول 20 صف
    python3 scripts/sheet_direction_review.py --all      # كل الصفوف
    python3 scripts/sheet_direction_review.py --since 2026-11-11
"""
import json, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
ROWS = '/tmp/g_full_rows.json'

def norm(s):
    s = (s or '').strip()
    s = re.sub(r'^(نادى|نادي)\s+', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\(\)\.\,،]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def main(argv):
    since = argv[argv.index('--since') + 1] if '--since' in argv else None
    show_all = '--all' in argv
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    clubs = {r['id']: norm(r['name_ar']) for r in db.execute("select id,name_ar from clubs")}
    teams = {}
    for r in db.execute("select t.id,t.name_ar,t.club_id from teams t"):
        teams[norm(r['name_ar'])] = r
    rows = [r for r in json.load(open(ROWS)) if len(r) > 7 and r[2] and r[3] and r[6] is not None and r[7] is not None]
    if since: rows = [r for r in rows if str(r[1]) >= since]
    ok, flipped, unknown = [], [], []
    for r in rows:
        d, tA, tB, vname, sA, sB = str(r[1]), r[2], r[3], r[5], int(float(r[6])), int(float(r[7]))
        a, b = teams.get(norm(tA)), teams.get(norm(tB))
        v = norm(vname)
        ca = clubs.get(a['club_id']) if a else None
        cb = clubs.get(b['club_id']) if b else None
        rec = (d, tA, sA, sB, tB, vname)
        if ca and v and (v == ca or v.startswith(ca) or ca.startswith(v)):
            ok.append(rec)
        elif cb and v and (v == cb or v.startswith(cb) or cb.startswith(v)):
            flipped.append(rec)
        else:
            unknown.append(rec)
    print('صفوف فيها نتيجة: %d' % len(rows))
    print('  اتجاه مطابق للاستيراد الحالي (الملعب بيخص الفريق الأول): %d' % len(ok))
    print('  اتجاه معكوس (الملعب بيخص الفريق التاني) — النتيجة اتسجلت بالمقلوب: %d' % len(flipped))
    print('  اتجاه غير مؤكد (ملعب محايد أو مش معروف) — محتاج مراجعة: %d' % len(unknown))
    lim = None if show_all else 20
    for label, lst in (('معكوس', flipped), ('غير مؤكد', unknown)):
        print('\n-- %s (%d)%s' % (label, len(lst), '' if show_all or len(lst) <= 20 else ' — أول 20'))
        for rec in (lst if lim is None else lst[:lim]):
            print('   %s | %s %d - %d %s | ملعب: %s' % rec)
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
