# -*- coding: utf-8 -*-
"""List a stage's upcoming fixtures inside its block on a tournament page.

Some merged tournament pages (the c-u14-girls.html design: <details class="pv-stg" id="stN">) list only
the matches that already have a score, so a stage that still has fixtures to play shows a match count
that does not match the list and hides today's games. Owner rule (via Main 20 Dec 2026): the block on the
tournament page must show today's fixtures with their time and venue, and a stage with matches still to
play never reads «انتهت».

Usage: stage_block_fixtures.py ROOT [PAGE ...] [--dry]
"""
import datetime, html, io, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
E = html.escape


def adate(d):
    y, m, dd = map(int, d.split('-'))
    return '%s %d %s %d' % (AR_D[datetime.date(y, m, dd).weekday()], dd, AR_M[m - 1], y)


def atime(t):
    h, mi = map(int, t.split(':')[:2])
    return '%d:%02d %s' % ((h - 1) % 12 + 1, mi, 'م' if h >= 12 else 'ص')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    root = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
    pages = args[1:] if args and args[0].startswith('/') else args
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    names = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from teams')}
    slug = {}
    for tid, sl in db.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
        if sl and tid not in slug:
            slug[tid] = sl
    ven = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from venues')}
    today = datetime.date.today().isoformat()
    if not pages:
        pages = ['p/' + f for f in sorted(os.listdir(root + '/p')) if f.startswith('c-') and f.endswith('.html')]
    changed = 0
    for page in pages:
        path = '%s/%s' % (root, page)
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf8').read()
        orig = s
        for m in list(re.finditer(r'<details class="pv-stg" id="st(\d+)">(.*?)</details>', s, re.S)):
            sid, block = int(m.group(1)), m.group(2)
            if 'class="pv-ms"' not in block:
                continue
            rows = db.execute("""select id,match_date,match_time,status,team_a_id,team_b_id,venue_id from matches
                                 where stage_id=? and match_date>=? and status!='finished'
                                 order by match_date,match_time,id""", (sid, today)).fetchall()
            add = ''
            for r in rows:
                if 'm-%d.html' % r['id'] in block:
                    continue
                a, b = r['team_a_id'], r['team_b_id']
                if not a or not b:
                    continue
                la = '<a class="tl" href="t-%s.html">%s</a>' % (slug[a], E(names[a])) if a in slug else E(names[a])
                lb = '<a class="tl" href="t-%s.html">%s</a>' % (slug[b], E(names[b])) if b in slug else E(names[b])
                small = adate(r['match_date']) + (' · ' + atime(r['match_time']) if r['match_time'] else '')
                if r['venue_id'] in ven:
                    small += ' · 📍 ' + E(ven[r['venue_id']])
                add += ('<div class="pv-m" data-mu="m-%d.html"><small>%s</small><div>%s <span class="vs">×</span> %s</div></div>'
                        % (r['id'], E(small), la, lb))
            if not add:
                continue
            if '<button class="pv-more"' in block:
                newblock = block.replace('<button class="pv-more"', add + '<button class="pv-more"', 1)
            else:
                k = block.rfind('</div>')
                newblock = block[:k] + add + block[k:]
            s = s[:m.start(2)] + newblock + s[m.end(2):]
            changed += 1
        if s != orig and not dry:
            io.open(path, 'w', encoding='utf8').write(s)
    print('stage_block_fixtures: %d stage block(s) given their upcoming fixtures%s' % (changed, ' (dry)' if dry else ''))


if __name__ == '__main__':
    main()
