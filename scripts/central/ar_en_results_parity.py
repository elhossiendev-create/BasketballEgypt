# -*- coding: utf-8 -*-
"""Arabic/English result parity for match pages.

For every finished match that has both an Arabic page (p/m-<id>.html) and an English twin
(en/p/m-<id>.html), the score printed on the two pages must be the same score and the same way round:
the right-hand team takes the right-hand score. Reports:

  missing_en   an Arabic match page with no English twin
  no_score_ar  Arabic page of a finished match that prints no score
  no_score_en  English twin of a finished match that prints no score
  mismatch     the two pages disagree (with the numbers found on each)

Usage: ar_en_results_parity.py [ROOT] [--json] [--fix]   (--fix rebuilds the English twin with
en_twin_pages.py for every mismatching / missing match it can build)
"""
import glob, json, os, re, sqlite3, subprocess, sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
AS_JSON = '--json' in sys.argv
FIX = '--fix' in sys.argv
DB = '/tmp/central/multi_v3.db'

AR_RE = re.compile(r'نتيجة المباراة:\s*(.+?)\s*(\d{1,3})\s*-\s*(\d{1,3})\s*(.+?)\s*\.')
EN_RE = re.compile(r'Final score:\s*(.+?)\s*(\d{1,3})\s*-\s*(\d{1,3})\s*(.+?)\s*\.')
EN_H1_RE = re.compile(r'<h1[^>]*>\s*(.+?)\s*(\d{1,3})\s*-\s*(\d{1,3})\s*(.+?)\s*</h1>')

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row


def text_of(path):
    s = open(path, encoding='utf8').read()
    return re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)


def scores_ar(path):
    m = AR_RE.search(text_of(path))
    return (m.group(1).strip(), int(m.group(2)), int(m.group(3)), m.group(4).strip()) if m else None


def scores_en(path):
    """Read the English twin's own Score table (team cell, score cell) — never a regex over the
    headline, because an Arabic team name such as «15 مايو» starts with digits."""
    t = text_of(path)
    m = re.search(r'Score</h2>(.*?)</table>', t, re.S)
    if not m:
        return None
    cells = [re.sub(r'<[^>]+>', ' ', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', m.group(1), re.S)]
    pairs = [(cells[i], cells[i + 1]) for i in range(0, len(cells) - 1, 2) if cells[i + 1].isdigit()]
    if len(pairs) < 2:
        return None
    (na, sa), (nb, sb) = pairs[0], pairs[1]
    return (re.sub(r'\s+', ' ', na), int(sa), int(sb), re.sub(r'\s+', ' ', nb))


missing_en, no_score_ar, no_score_en, mismatch = [], [], [], []
ids = sorted(int(os.path.basename(f)[2:-5]) for f in glob.glob(os.path.join(ROOT, 'p', 'm-*.html'))
             if os.path.basename(f)[2:-5].isdigit())
for mid in ids:
    r = db.execute("""select m.score_a, m.score_b, m.status, ta.name_ar tan, tb.name_ar tbn
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      where m.id=?""", (mid,)).fetchone()
    if not r:
        continue
    finished = r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None
    en_path = os.path.join(ROOT, 'en', 'p', 'm-%d.html' % mid)
    if not os.path.exists(en_path):
        missing_en.append(mid)
        continue
    if not finished:
        continue
    a = scores_ar(os.path.join(ROOT, 'p', 'm-%d.html' % mid))
    e = scores_en(en_path)
    if not a:
        no_score_ar.append(mid)
    if not e:
        no_score_en.append(mid)
    if a and e:
        if (a[1], a[2]) != (r['score_a'], r['score_b']) or (e[1], e[2]) != (r['score_a'], r['score_b']):
            mismatch.append({'id': mid, 'db': [r['score_a'], r['score_b']], 'ar': [a[1], a[2]],
                             'en': [e[1], e[2]], 'teams': [r['tan'], r['tbn']]})

rep = {'pages': len(ids), 'missing_en': missing_en, 'no_score_ar': no_score_ar,
       'no_score_en': no_score_en, 'mismatch': mismatch,
       'counts': {'missing_en': len(missing_en), 'no_score_ar': len(no_score_ar),
                  'no_score_en': len(no_score_en), 'mismatch': len(mismatch)}}

if FIX:
    buildable = {row[0] for row in db.execute(
        "select m.id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id")}
    todo = sorted({x for x in missing_en if x in buildable} | {m['id'] for m in mismatch}
                  | {x for x in no_score_en if x in buildable})
    if todo:
        script = os.path.join(ROOT, 'scripts', 'central', 'en_twin_pages.py')
        subprocess.run([sys.executable, script, 'match'] + [str(i) for i in todo], check=False,
                       stdout=subprocess.DEVNULL)
    rep['fixed'] = len(todo)

if AS_JSON:
    print(json.dumps(rep, ensure_ascii=False))
else:
    print('match pages scanned:', rep['pages'])
    for k, v in rep['counts'].items():
        print('%-12s %d' % (k, v))
    for m in mismatch[:20]:
        print('  mismatch m-%d %s vs %s | db %s | ar %s | en %s'
              % (m['id'], m['teams'][0], m['teams'][1], m['db'], m['ar'], m['en']))
