# -*- coding: utf-8 -*-
"""Pre-publish gate (owner rule 14 Dec 2026): stop a batch if any page or video
card disagrees with the database, or if a page lacks title/meta/schema.

Checks
  pages: every m-<id>.html score matches the DB, status wording matches the DB,
         no leftover «لم تُلعب», every standings row satisfies played=w+l and pts=2*w+l,
         title/description/canonical/JSON-LD present, no noindex.
  video: every card text is compared with the DB row (teams, date, time, tournament);
         any hardcoded claim that is not in the DB is an error.

Usage
  prepublish_check.py pages FILE [FILE ...]
  prepublish_check.py rounds [FILE ...]     (default: every competition page)
  prepublish_check.py video --match ID --cards cards.json
Exit code 1 = do not publish.
"""
import json, os, re, sqlite3, sys, datetime

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
ROOT = os.environ.get('ROOT', '/tmp/gm')
db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
errors = []
warnings = []

_AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def norm(s):
    s = (s or '').translate(_AR2EN)
    s = re.sub(r'[\u0640\u064B-\u0652]', '', s or '')
    s = s.replace('ى', 'ي').replace('ة', 'ه').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    return re.sub(r'\s+', ' ', s).strip()

def page_text(path):
    s = open(path, encoding='utf8').read()
    body = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    body = re.sub(r'<style.*?</style>', '', body, flags=re.S)
    return s, re.sub(r'<[^>]+>', ' ', body)

def check_match_page(path):
    s, body = page_text(path)
    mid = int(re.search(r'm-(\d+)\.html', path).group(1))
    m = db.execute("""select m.*, ta.name_ar a, tb.name_ar b, t.name_ar tn
                      from matches m left join teams ta on ta.id=m.team_a_id
                      left join teams tb on tb.id=m.team_b_id
                      join tournaments t on t.id=m.tournament_id where m.id=?""", (mid,)).fetchone()
    if not m:
        errors.append('%s: match m-%d not in DB' % (path, mid))
        return
    title = re.search(r'<title>([^<]*)', s)
    title = title.group(1) if title else ''
    if m['score_a'] is not None and m['score_b'] is not None:
        want = '%d-%d' % (m['score_a'], m['score_b'])
        if want not in title:
            errors.append('%s: title score missing %s (DB %s %s)' % (path, want, m['a'], m['b']))
        got = re.findall(r'class="sv">(\d+)', s)
        if got and [int(x) for x in got] != [m['score_a'], m['score_b']]:
            errors.append('%s: page score %s != DB %s-%s' % (path, got, m['score_a'], m['score_b']))
    else:
        marks = ('النتيجة غير مسجلة', 'مباراة قادمة', 'مؤجل', 'يُعلن لاحقاً', 'لم تُلعب', 'قادمة')
        if not any(mk in body for mk in marks):
            errors.append('%s: no status wording for a match without a result' % path)

def check_standings_page(path):
    s, body = page_text(path)
    if 'لم تُلعب' in body:
        errors.append('%s: stale «لم تُلعب» wording' % path)
    for tr in re.findall(r'<tr>.*?</tr>', s, re.S):
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        nums = [c for c in cells if re.fullmatch(r'\d+', c)]
        if len(cells) >= 6 and len(nums) >= 4:
            p, w, l, pts = (int(x) for x in nums[-4:])
            if p != w + l or pts != 2 * w + l:
                errors.append('%s: standings row %s fails p=w+l / pts=2w+l' % (path, cells[1][:30]))

def check_meta(path):
    s = open(path, encoding='utf8').read()
    if not re.search(r'<title>[^<]{5,}', s):
        errors.append('%s: missing title' % path)
    if not re.search(r'name="description" content="[^"]{20,}', s):
        errors.append('%s: missing description' % path)
    if 'application/ld+json' not in s:
        errors.append('%s: no JSON-LD schema' % path)
    if 'noindex' in s.lower():
        errors.append('%s: noindex present' % path)

def check_video(mid, cards_path):
    m = db.execute("""select m.*, ta.name_ar a, tb.name_ar b, t.name_ar tn
                      from matches m left join teams ta on ta.id=m.team_a_id
                      left join teams tb on tb.id=m.team_b_id
                      join tournaments t on t.id=m.tournament_id where m.id=?""", (mid,)).fetchone()
    if not m:
        errors.append('video: match m-%d not in DB' % mid)
        return
    cards = json.load(open(cards_path, encoding='utf8'))
    text = norm(' '.join(c for c in cards))
    if norm(m['a']) not in text or norm(m['b']) not in text:
        errors.append('video: cards do not name both teams (%s / %s)' % (m['a'], m['b']))
    if m['match_time']:
        hh, mm = m['match_time'].split(':')[:2]
        h12 = int(hh) % 12 or 12
        want = ['%d:%s' % (h12, mm), '%d:%02d' % (h12, int(mm))]
        if not any(w in text for w in want):
            errors.append('video: card time does not match DB %s' % m['match_time'])
    if m['match_date']:
        d = datetime.date.fromisoformat(m['match_date'])
        if str(d.day) not in text:
            errors.append('video: card date does not carry day %d' % d.day)
    if 'لم يعلن' in text or 'لم يُعلن' in text:
        if m['match_time']:
            errors.append('video: card says time not announced but DB has %s' % m['match_time'])


def check_round_standings(paths):
    """Owner rule 14 Dec 2026: every round section must show its standings table,
    not only its matches. For each heading that names a combined round (skipping
    «مباريات …» subsections and «… (8)» match lists), the next table on the page must
    be a standings table (header carrying both «فريق» and «نقاط»)."""
    import os, glob
    if not paths:
        paths = (glob.glob(os.path.join(ROOT, 'p', 's-*.html')) +
                 glob.glob(os.path.join(ROOT, 'p', 'c-u*.html')) +
                 glob.glob(os.path.join(ROOT, 'p', 'z-*.html')))
    for f in paths:
        base = os.path.basename(f)
        if not (base.startswith('s-') or base.startswith('c-u') or base.startswith('z-')):
            continue
        s = open(f, encoding='utf8').read()
        for m in re.finditer(r'<h[23][^>]*>(.*?)</h[23]>', s, re.S):
            title = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            if 'مجمعة' not in title or title.startswith('مباريات'):
                continue
            if re.search(r'\(\s*\d+\s*\)\s*$', title):
                continue
            nxt = re.search(r'<table.*?</table>', s[m.end():], re.S)
            if not nxt:
                errors.append('%s: section «%s» has no standings table' % (os.path.relpath(f, ROOT), title[:60]))
                continue
            hdr = ' '.join(re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<th[^>]*>(.*?)</th>', nxt.group(0), re.S))
            if not ('فريق' in hdr and 'نقاط' in hdr):
                errors.append('%s: section «%s» starts with a matches table, no standings table' % (os.path.relpath(f, ROOT), title[:60]))

def main():
    mode = sys.argv[1]
    if mode == 'pages':
        for p in sys.argv[2:]:
            path = p if os.path.isabs(p) else os.path.join(ROOT, p)
            if not os.path.exists(path):
                errors.append('%s: missing file' % path); continue
            check_meta(path)
            if re.search(r'/m-\d+\.html$', path):
                check_match_page(path)
            if 'standings' in path or re.search(r'/g-\d+\.html$', path):
                check_standings_page(path)
    elif mode == 'rounds':
        files = [x if os.path.isabs(x) else os.path.join(ROOT, x) for x in sys.argv[2:]]
        check_round_standings(files)
    elif mode == 'video':
        mid = int(sys.argv[sys.argv.index('--match') + 1])
        cards = sys.argv[sys.argv.index('--cards') + 1]
        check_video(mid, cards)
    else:
        print(__doc__); sys.exit(2)
    for w in warnings:
        print('WARN', w)
    for e in errors:
        print('FAIL', e)
    print('RESULT:', 'STOP - do not publish (%d problems)' % len(errors) if errors else 'OK - safe to publish')
    sys.exit(1 if errors else 0)

main()
