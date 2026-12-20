# -*- coding: utf-8 -*-
"""Site-wide generator for Cairo competition pages (p/c-*.html).

For every Cairo competition page it finds which tournament(s) the page belongs to (from the
match ids already linked on the page), then makes sure every stage of those tournaments that
has matches has a stage block on the page, rebuilt from the DB.

Usage:
  cairo_comp_gen.py [ROOT] [--dry] [--refresh]
    default        only ADD stages that have matches but no block on the page (safe)
    --refresh      also rebuild existing stage blocks (standings kept verbatim)
    --dry          show what would change, write nothing
    --stage=ID[,ID] limit the run to these stage ids (used to refresh one stage's
                   match rows after a result lands, without rebuilding every page)
"""
import sys, os, re, glob
sys.path.insert(0, '/tmp/central')
import cairo_comp_lib as L

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0]
DRY = '--dry' in sys.argv
REFRESH = '--refresh' in sys.argv
ONLY = set()
for a in sys.argv[1:]:
    if a.startswith('--stage='):
        ONLY = set(int(x) for x in a.split('=', 1)[1].split(',') if x.strip().isdigit())

c = L.conn()
pages = sorted(glob.glob(os.path.join(ROOT, 'p', 'c-*.html')))
print('pages: %d | mode: %s%s' % (len(pages), 'refresh' if REFRESH else 'missing-only', ' (dry)' if DRY else ''))
tot_add = tot_ref = 0
for p in pages:
    page = open(p, encoding='utf8').read()
    mids = re.findall(r'data-mu="m-(\d+)\.html"', page)
    if not mids:
        continue
    tids = []
    for r in c.execute('select distinct tournament_id from matches where id in (%s)' % ','.join(mids)):
        if r[0] and r[0] not in tids:
            tids.append(r[0])
    if not tids:
        continue
    out, added, refreshed, notes = page, [], [], []
    present_ids = set(int(x) for x in mids)
    for tid in tids:
        stages = c.execute("""select s.id,s.name_ar,(select count(*) from matches m where m.stage_id=s.id)
            from stages s where s.tournament_id=? order by s.id""", (tid,)).fetchall()
        for sid, sname, nm in stages:
            if not nm:
                continue
            if ONLY and sid not in ONLY:
                continue
            has = ('id="st%d"' % sid) in out
            if has and not REFRESH:
                continue
            if not has and REFRESH:
                continue  # refresh mode never adds blocks
            if not has and not REFRESH:
                smids = set(r[0] for r in c.execute('select id from matches where stage_id=?', (sid,)))
                if smids and smids <= present_ids:
                    continue  # this round's matches are already listed on the page
            block, n, why = L.build_block(c, out, sid)
            if not block:
                notes.append('stage %d (%s): %s' % (sid, sname, why))
                continue
            new, how = L.apply_block(out, sid, block)
            if new == out:
                continue
            out = new
            present_ids |= set(r[0] for r in c.execute('select id from matches where stage_id=?', (sid,)))
            (refreshed if has else added).append('%d:%s(%d)' % (sid, sname, n))
    if out != page:
        if not DRY:
            open(p, 'w', encoding='utf8').write(out)
        tot_add += len(added)
        tot_ref += len(refreshed)
        print('%-34s t%-6s added %-40s refreshed %s' % (os.path.basename(p), ','.join(map(str, tids)), ','.join(added) or '-', ','.join(refreshed) or '-'))
    for n in notes:
        print('   note %s: %s' % (os.path.basename(p), n))
print('total stages added %d, refreshed %d' % (tot_add, tot_ref))
