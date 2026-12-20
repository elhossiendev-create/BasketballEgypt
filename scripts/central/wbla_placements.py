# -*- coding: utf-8 -*-
"""«تصفية المراكز» on the WBLA 2026 tournament page (AR + EN), built from the database.

Main 20 Dec 2026: every placement match (5th-6th, 7th-8th, 9th-10th ...) listed in one place
with its result, instead of being scattered across the results page and the team pages.
Only finished matches with a score are listed: no empty section, and when nothing is finished
the block is removed. Idempotent via markers. Usage: wbla_placements.py ROOT
"""
import io, os, re, sqlite3, sys, html, datetime

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
AR_MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
EN_MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
START, END = '<!--wbla-placements-start-->', '<!--wbla-placements-end-->'

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
rows = db.execute("""
  select m.id, m.match_date, m.score_a, m.score_b, m.status, m.notes,
         coalesce(ta.name_ar, m.slot_a) a, coalesce(tb.name_ar, m.slot_b) b
  from matches m
  join stages s on s.id = m.stage_id
  left join teams ta on ta.id = m.team_a_id
  left join teams tb on tb.id = m.team_b_id
  where s.tournament_id = 115
    and (m.notes like '%تحديد المركزين%' or m.notes like '%تصفية المركزين%')
  order by m.match_date, m.match_time, m.id""").fetchall()

def label(notes):
    m = re.search(r'المركز(?:ين|ين)\s*([٠-٩0-9]+)\s*[–\-]\s*([٠-٩0-9]+)', notes or '')
    return (m.group(1), m.group(2)) if m else None

items = []
for r in rows:
    lab = label(r['notes'])
    if not lab:
        continue
    if r['status'] != 'finished' or r['score_a'] is None or r['score_b'] is None:
        continue
    items.append(dict(id=r['id'], d=r['match_date'], a=r['a'], b=r['b'],
                      sa=r['score_a'], sb=r['score_b'], lab=lab))

def ar_num(s):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in s)

def ar_date(d):
    try:
        y, m, day = [int(x) for x in d.split('-')]
        return '%d %s %d' % (day, AR_MON[m - 1], y)
    except Exception:
        return d or ''

def en_date(d):
    try:
        y, m, day = [int(x) for x in d.split('-')]
        return '%d %s %d' % (day, EN_MON[m - 1], y)
    except Exception:
        return d or ''

def en_name(n):
    # "C.N.S.S. (سي إن إس إس)" -> "C.N.S.S."
    return re.sub(r'\s*\([^)]*\)\s*$', '', n or '').strip() or (n or '')

def order_key(it):
    return int(ar_num(it['lab'][0]).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')))

items.sort(key=order_key)

if not items:
    print('wbla_placements: no finished placement match — nothing inserted')
else:
    ar = ['<h2>تصفية المراكز</h2><div class="tw"><table class="wb-t"><thead><tr>'
          '<th>المركز</th><th>التاريخ</th><th>المباراة</th><th>النتيجة</th></tr></thead><tbody>']
    en = ['<h2>Placement games</h2><div class="tw"><table class="wb-t"><thead><tr>'
          '<th>Place</th><th>Date</th><th>Match</th><th>Result</th></tr></thead><tbody>']
    for it in items:
        rank = '%s–%s' % (ar_num(it['lab'][0]), ar_num(it['lab'][1]))
        ar.append('<tr><td>%s</td><td>%s</td><td class="l"><a class="wb-a" href="wbla-match-%d.html">%s</a> × '
                  '<a class="wb-a" href="wbla-match-%d.html">%s</a></td><td dir="ltr"><b>%d–%d</b></td></tr>'
                  % (rank, E(ar_date(it['d'])), it['id'], E(it['a']), it['id'], E(it['b']), it['sa'], it['sb']))
        en.append('<tr><td>%s</td><td>%s</td><td class="l"><a class="wb-a" href="wbla-match-%d.html">%s</a> vs '
                  '<a class="wb-a" href="wbla-match-%d.html">%s</a></td><td dir="ltr"><b>%d–%d</b></td></tr>'
                  % (it['lab'][0].replace('٠','0').replace('١','1').replace('٢','2').replace('٣','3').replace('٤','4')
                     .replace('٥','5').replace('٦','6').replace('٧','7').replace('٨','8').replace('٩','9') + '–' +
                     it['lab'][1].replace('٠','0').replace('١','1').replace('٢','2').replace('٣','3').replace('٤','4')
                     .replace('٥','5').replace('٦','6').replace('٧','7').replace('٨','8').replace('٩','9'),
                     E(en_date(it['d'])), it['id'], E(en_name(it['a'])), it['id'], E(en_name(it['b'])), it['sa'], it['sb']))
    ar.append('</tbody></table></div>')
    en.append('</tbody></table></div>')
    block_ar = START + ''.join(ar) + END
    block_en = START + ''.join(en) + END

    def apply(page, block, anchor):
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            print('wbla_placements: %s missing' % page); return
        s = io.open(p, encoding='utf8').read()
        if START in s:
            s2 = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _m: block, s, flags=re.S)
        elif anchor in s:
            s2 = s.replace(anchor, block + anchor, 1)
        else:
            print('wbla_placements: anchor not found in %s' % page); return
        if s2 != s:
            io.open(p, 'w', encoding='utf8').write(s2)
            print('wbla_placements: %s -> %d placement match(es)' % (page, len(items)))
        else:
            print('wbla_placements: %s unchanged' % page)

    apply('p/wbla-2026.html', block_ar, '<h2>الفرق</h2>')
    # the EN tournament page is served at /en/p/wbla-2026 (a _redirects rule sends
    # en/p/en-wbla-2026.html there), so both files carry the block
    apply('en/p/wbla-2026.html', block_en, '<h2>Teams</h2>')
    apply('en/p/en-wbla-2026.html', block_en, '<h2>Teams</h2>')
