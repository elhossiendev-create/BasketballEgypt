# -*- coding: utf-8 -*-
"""Fail when the number shown next to a team's name is not that team's score.

Reading the HTML is not enough: the order a score is displayed in depends on the bidi
direction of the page and of the score span, so this measures it. Chrome renders each
page, and for every score the position of the two numbers is read with
getBoundingClientRect (the numbers through a Range over the text node) and compared with
the position of the two team names.

Two properties are checked on every measured score:
  1. the number nearest the first team is the first number in the DOM, and the number
     nearest the second team is the second one (i.e. the line reads team1 score1 score2
     team2 in both directions);
  2. on a match page the DOM numbers are the stored score, score_a then score_b.

Usage: check_score_order.py ROOT [--limit N] [--offset N] [--pool N] [--cards-only] [--skip-if-no-chrome]
Exit code 1 on any mismatch, 2 when the tree cannot be measured (no browser).
"""
import json, os, re, socket, sqlite3, subprocess, sys, tempfile, time, urllib.request

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 0
OFFSET = 0
POOL = 6
CARDS_ONLY = '--cards-only' in sys.argv
SKIP_NO_CHROME = '--skip-if-no-chrome' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--limit':
        LIMIT = int(sys.argv[i + 1])
    if a == '--offset':
        OFFSET = int(sys.argv[i + 1])
    if a == '--pool':
        POOL = int(sys.argv[i + 1])


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def find_chrome():
    for name in ('google-chrome', 'chromium', 'chromium-browser', 'chrome'):
        p = subprocess.run(['which', name], capture_output=True, text=True).stdout.strip()
        if p:
            return p
    return None


chrome = find_chrome()
node = subprocess.run(['which', 'node'], capture_output=True, text=True).stdout.strip()
if not chrome or not node:
    msg = 'score order check skipped: %s missing' % ('chrome' if not chrome else 'node')
    print(msg)
    sys.exit(2 if SKIP_NO_CHROME else 1)

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
jobs = []
if not CARDS_ONLY:
    for r in db.execute("""select id, score_a, score_b from matches
                           where status='finished' and score_a is not null and score_b is not null"""):
        f = '%s/p/m-%d.html' % (ROOT, r['id'])
        if os.path.exists(f):
            jobs.append(('match', 'p/m-%d.html' % r['id'], [str(r['score_a']), str(r['score_b'])]))
for name in sorted(os.listdir(ROOT + '/p')):
    if name.startswith('day-') and name.endswith('.html'):
        jobs.append(('cards', 'p/' + name, None))
import glob
for pat in ('p/box-*.html', 'p/c-u1*.html', 'p/c-u2*.html', 'p/*super*.html', 'p/wbla-match-*.html'):
    for f in sorted(glob.glob(os.path.join(ROOT, pat)))[:3]:
        jobs.append(('sample', os.path.relpath(f, ROOT), None))
for name in ('p/matches.html', 'en/p/en-match-center.html', 'p/wbla-2026-matches.html'):
    if os.path.exists(ROOT + '/' + name):
        jobs.append(('cards', name, None))
jobs.sort(key=lambda j: (j[0] != 'match', j[1]))
if OFFSET:
    jobs = jobs[OFFSET:]
if LIMIT:
    jobs = jobs[:LIMIT]

http_port = free_port()
cdp_port = free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(http_port), '--bind', '127.0.0.1', '--directory', ROOT],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
prof = tempfile.mkdtemp(prefix='cso-')
browser = subprocess.Popen([chrome, '--headless=new', '--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage',
                            '--blink-settings=imagesEnabled=false', '--remote-debugging-port=%d' % cdp_port, '--user-data-dir=' + prof, 'about:blank'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try:
            urllib.request.urlopen('http://127.0.0.1:%d/json/version' % cdp_port, timeout=1).read()
            break
        except Exception:
            time.sleep(0.2)
    lst = tempfile.mktemp(suffix='.json')
    out = tempfile.mktemp(suffix='.json')
    with open(lst, 'w', encoding='utf-8') as fh:
        json.dump([{'url': 'http://127.0.0.1:%d/%s' % (http_port, j[1]), 'expect': j[2]} for j in jobs], fh)
    env = dict(os.environ, CDP_PORT=str(cdp_port))
    t0 = time.time()
    run = subprocess.run([node, os.path.join(HERE, 'measure_score_order.mjs'), lst, out, str(POOL)],
                         capture_output=True, text=True, env=env)
    if run.returncode != 0:
        print('score order check: the browser run failed\n' + run.stderr[-800:])
        sys.exit(1)
    res = json.load(open(out, encoding='utf-8'))
    elapsed = time.time() - t0
finally:
    browser.terminate(); srv.terminate()
    for p in (browser, srv):
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()

kind = {j[1]: j[0] for j in jobs}
measured = 0
scores = 0
bad = []
notes = []
for r in res:
    page = r['url'].split('/p/', 1)[1] if '/p/' in r['url'] else r['url']
    page = 'p/' + page if not page.startswith('en/') else page
    if r['error'] or not r['value']:
        bad.append((page, 'page could not be measured: %s' % (r['error'] or 'no result')))
        continue
    data = json.loads(r['value'])
    items = data.get('items') or []
    bare = data.get('bare') or []
    for b in bare:
        scores += 1
        if b['near1'] != b['nums'][0]['v'] or b['near2'] != b['nums'][1]['v']:
            bad.append((page, 'bare score %r puts %s next to team 1 and %s next to team 2 (x %d / %d)'
                        % (b['text'], b['near1'], b['near2'], b['nums'][0]['l'], b['nums'][1]['l'])))
    if not items and bare:
        measured += 1
        continue
    if not items and not bare:
        # a card list can be hidden behind its filter until the visitor picks one, and the
        # WBLA pages draw their scores in their own markup; neither is a wrong pairing.
        notes.append(page)
        continue
    measured += 1
    for k, it in enumerate(items):
        for bi, b in enumerate(it['blocks']):
            scores += 1
            if not b.get('inside'):
                bad.append((page, 'the score %s of %s is outside that team\'s own block (x %d..%d vs block %d..%d)'
                            % (b['score'], b['name'], b['sc']['l'], b['sc']['r'], b['blk']['l'], b['blk']['r'])))
            if b.get('dx', 0) > 60:
                bad.append((page, 'the score %s sits %dpx from the centre of %s' % (b['score'], b['dx'], b['name'])))
        if k == 0 and r['expect']:
            got = [b['score'] for b in it['blocks']]
            if got != r['expect']:
                bad.append((page, 'blocks show %s but the database has %s' % (' - '.join(got), ' - '.join(r['expect']))))

print('score order check: %d page(s) measured, %d score(s), %d problem(s), %d page(s) with no .sc score, %.0fs'
      % (measured, scores, len(bad), len(notes), elapsed))
for b in bad:
    print('  %s | %s' % b)
sys.exit(0 if not bad else 1)
