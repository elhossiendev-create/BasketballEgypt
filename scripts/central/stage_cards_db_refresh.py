# -*- coding: utf-8 -*-
"""Refresh the match cards inside a stage block from the database, and nothing else.

cairo_comp_gen.py --refresh rebuilds the whole stage block, which also throws away anything
a later script had inserted into it (the «المراكز ١–٤ / ٥–٨» placement tables, for one).
That is why a result recorded after the nightly build could sit in the tables but not on the
cards: only the tables were being re-inserted, the cards stayed as they were built.

This script replaces just the «المباريات (N)» sub-block inside each stage block, from the
`matches` table. Standings, placement tables, champion banners and notes are left untouched.

Usage:
  stage_cards_db_refresh.py [ROOT] [--stage=ID[,ID]] [--recent=N] [--dry]
    --recent=N   only stages with a finished match played in the last N days (nightly wiring)
    --dry        show what would change, write nothing
"""
import datetime, glob, io, os, re, sys

sys.path.insert(0, '/tmp/central')
import cairo_comp_lib as L

ROOT = '/tmp/gm'
for a in sys.argv[1:]:
    if not a.startswith('--'):
        ROOT = a.rstrip('/')
DRY = '--dry' in sys.argv
ONLY = set()
for a in sys.argv[1:]:
    if a.startswith('--stage='):
        ONLY |= set(int(x) for x in a.split('=', 1)[1].split(',') if x.strip().isdigit())

c = L.conn()
for a in sys.argv[1:]:
    if a.startswith('--recent='):
        days = int(a.split('=', 1)[1])
        since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
        ONLY |= set(r[0] for r in c.execute(
            "select distinct stage_id from matches where status='finished' and score_a is not null and match_date >= ?",
            (since,)))
if not ONLY:
    print('stage_cards_db_refresh: nothing selected (use --stage= or --recent=)')
    sys.exit(0)

MK = '<details class="grp"><summary>المباريات ('
changed = pages = 0


def stale(c, sid, sub):
    """True only when the block's cards really disagree with the database.

    Blocks built by older generators differ in markup (the ✓ winner marker, the 📍 venue
    icon, «قادمة» on fixtures). Rewriting them just for the difference churns pages that are
    already right, so a block is refreshed only when it is missing a match the DB holds, lists
    one the DB does not, or shows a finished match without its score.
    """
    db = {r[0]: (r[1], r[2]) for r in c.execute(
        'select id, score_a, score_b from matches where stage_id=? and match_date is not null', (sid,))}
    found = [int(x) for x in re.findall(r'data-mu="m-(\d+)\.html"', sub)]
    if set(found) != set(db):
        return True
    starts = [(m.group(1), m.start()) for m in re.finditer(r'data-mu="m-(\d+)\.html"', sub)]
    for i, (mid, at) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(sub)
        sa, sb = db.get(int(mid), (None, None))
        if sa is None or sb is None:
            continue
        chunk = sub[at:end]
        sc = re.search(r'class="sc">(\d+)\s*-\s*(\d+)<', chunk)
        if sc:
            got = (int(sc.group(1)), int(sc.group(2)))
        else:
            sv = re.findall(r'class="sv">(\d+)<', chunk)
            got = (int(sv[0]), int(sv[1])) if len(sv) == 2 else None
        if got != (sa, sb):
            return True
    return False

# stage ids are page-local on the shared c-*.html pages: c-u16-boys.html carries a block with
# id="st1" that holds U16 matches, not stage 1 of the U14 boys tournament. Only touch a stage on a
# page that actually lists matches of that stage's tournament.
stage_tid = {r[0]: r[1] for r in c.execute('select id, tournament_id from stages')}
match_tid = {}
for p in sorted(glob.glob(os.path.join(ROOT, 'p', 'c-*.html'))):
    page = io.open(p, encoding='utf8').read()
    out, did = page, []
    page_tids = set()
    for mid in set(re.findall(r'data-mu="m-(\d+)\.html"', page)):
        if int(mid) not in match_tid:
            r = c.execute('select tournament_id from matches where id=?', (int(mid),)).fetchone()
            match_tid[int(mid)] = r[0] if r else None
        if match_tid[int(mid)]:
            page_tids.add(match_tid[int(mid)])
    for sid in sorted(ONLY):
        if stage_tid.get(sid) not in page_tids:
            continue
        marker = 'id="st%d"' % sid
        if marker not in out:
            continue
        block, n, why = L.build_block(c, out, sid)
        if not block:
            print('   skip %s st%d: %s' % (os.path.basename(p), sid, why))
            continue
        k = block.find(MK)
        if k < 0:
            continue
        newm = block[k:L.block_end(block, k)]
        s0 = out.rfind('<details', 0, out.find(marker))
        e0 = L.block_end(out, s0)
        old = out[s0:e0]
        k2 = old.find(MK)
        if k2 < 0:
            continue
        oldm = old[k2:L.block_end(old, k2)]
        if oldm == newm:
            continue
        if not stale(c, sid, oldm):
            continue
        out = out[:s0] + old[:k2] + newm + old[L.block_end(old, k2):] + out[e0:]
        # the block's own title carries the stage's match count; a stage that grew after the
        # block was built kept the old number («الدور النهائي (4)» above twelve cards).
        out = re.sub(r'(<summary><a class="shl" href="#st%d">[^<]*?)\(\d+\)(</a></summary>)' % sid,
                     lambda m: m.group(1) + '(%d)' % n + m.group(2), out, count=1)
        did.append('%d(%d)' % (sid, n))
    if out != page:
        pages += 1
        changed += len(did)
        print('%-34s cards refreshed %s' % (os.path.basename(p), ','.join(did)))
        if not DRY:
            io.open(p, 'w', encoding='utf8').write(out)
print('stage_cards_db_refresh: %d page(s), %d stage block(s)%s' % (pages, changed, ' (dry)' if DRY else ''))
