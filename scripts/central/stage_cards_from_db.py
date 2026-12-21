# -*- coding: utf-8 -*-
"""Make sure every match in a stage has its card in the stage block on a page.

A match row that is restored in the database (for example a fixture whose row had gone missing)
must appear in the stage's match list, otherwise the page hides it. This appends a card for any
match in the stage that the block does not show yet, in the same markup the page already uses:
two teams, the date and the time and the venue, and a score only when the database has one.

Usage: stage_cards_from_db.py ROOT PAGE STAGE_ID [--dry]
"""
import html
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
E = html.escape


def clock(t):
    if not t:
        return ''
    h, m = t[:5].split(':')
    h = int(h)
    suf = 'ص' if h < 12 else 'م'
    h12 = h % 12 or 12
    return '%02d:%s %s' % (h12, m, suf)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/')
        args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    tname = con.execute('select t.name_ar from stages s join tournaments t on t.id=s.tournament_id where s.id=?', (sid,)).fetchone()[0]
    teams = {r['id']: r['name_ar'] for r in con.execute('select id,name_ar from teams')}
    venues = {r['id']: r['name_ar'] for r in con.execute('select id,name_ar from venues')}
    path = os.path.join(root, page)
    s = open(path, encoding='utf-8').read()
    i = s.find('id="st%d"' % sid)
    if i < 0:
        i, end = 0, len(s)          # page without a stage anchor: work on the whole page
    else:
        nxt = s.find('id="st', i + 5)
        end = nxt if nxt > 0 else len(s)
    blk = s[i:end]
    have = set(re.findall(r'data-mu="m-(\d+)\.html"', blk))
    links = {}
    for href, name in re.findall(r'<a class="tl" href="([^"]+)">(?:<span[^>]*>)?([^<]+)', blk):
        links.setdefault(html.unescape(name).strip(), href)
    rows = [dict(r) for r in con.execute(
        'select * from matches where stage_id=? order by match_date, match_time, id', (sid,))]
    added = 0
    for r in rows:
        if str(r['id']) in have:
            continue
        d = r['match_date'] or ''
        try:
            import datetime
            dt = datetime.date.fromisoformat(d)
            day_ar = '%s %d %s %d' % (WD[dt.weekday()], dt.day, MON[dt.month - 1], dt.year)
            day_lbl = '%s %02d/%02d' % (WD[dt.weekday()], dt.day, dt.month)
        except Exception:
            day_ar, day_lbl = d, d
        def team_link(tid):
            nm = teams.get(tid, '')
            href = links.get(nm)
            return '<a class="tl" href="%s">%s</a>' % (href, E(nm)) if href else E(nm)
        a, b = team_link(r['team_a_id']), team_link(r['team_b_id'])
        score = ''
        if r['score_a'] is not None and r['score_b'] is not None:
            score = ' <span class="sc">%d - %d</span> ' % (r['score_a'], r['score_b'])
            vs = '<span class="tl">%s</span>%s<span class="tl">%s</span>' % (a, score, b)
        else:
            vs = '%s × %s' % (a, b)
        tail = ' | '.join(x for x in (clock(r['match_time']), E(venues.get(r['venue_id'], ''))) if x)
        if 'مبدئية' in (r.get('notes') or ''):
            tail = 'انتهت | ' + tail + ' · النتيجة مبدئية'
        has_page = os.path.exists(os.path.join(root, 'p', 'm-%d.html' % r['id']))
        head = ('<a href="m-%d.html">%s | %s</a>' % (r['id'], E(tname), day_ar)) if has_page \
            else ('%s | %s' % (E(tname), day_ar))
        card = ('<div class="mc" data-mu="m-%d.html"><small>%s</small>'
                '<div class="vs">%s</div><small>%s</small></div>'
                % (r['id'], head, vs, tail))
        # append inside the day group when it exists, else open a new one at the end of the list
        dm = re.search(r'(<details class="grp dt"><summary>%s \((\d+)\)</summary><div class="gin">)' % re.escape(day_lbl), blk)
        if dm:
            pos = dm.end()
            blk = blk[:pos] + card + blk[pos:]
            newn = int(dm.group(2)) + 1
            blk = blk.replace('<summary>%s (%d)</summary>' % (day_lbl, newn - 1),
                              '<summary>%s (%d)</summary>' % (day_lbl, newn), 1)
        else:
            grp = ('<details class="grp dt"><summary>%s (1)</summary><div class="gin">%s</div></details>'
                   % (day_lbl, card))
            m = re.search(r'<details class="grp"><summary>المباريات \((\d+)\)</summary><div class="gin">', blk)
            if not m:
                # flat list (stage page): put the card after the last card of the same day
                same = None
                for mm in re.finditer(r'<div class="mc[^"]*" data-mu="m-(\d+)\.html">', blk):
                    cid = int(mm.group(1))
                    row = con.execute('select match_date from matches where id=?', (cid,)).fetchone()
                    if row and row[0] == d:
                        same = mm
                if same:
                    tail_pos = blk.find('</small></div>', same.end())
                    if tail_pos > 0:
                        cut = tail_pos + len('</small></div>')
                        blk = blk[:cut] + card + blk[cut:]
                        added += 1
                        continue
                print('no match list in this block'); return
            if m:
                blk = blk[:m.end()] + grp + blk[m.end():]
                blk = blk.replace('<summary>المباريات (%s)</summary>' % m.group(1),
                                  '<summary>المباريات (%d)</summary>' % (int(m.group(1)) + 1), 1)
            else:
                print('no match list in this block'); return
        added += 1
    def recount(t):
        t = re.sub(r'(<details class="grp dt"><summary>)([^<(]+) \((\d+)\)(</summary>)',
                   lambda m: m.group(1) + m.group(2) + ' (%d)' % len(re.findall(r'data-mu="m-', m.group(0))) + m.group(4), t)
        return t
    for m in list(re.finditer(r'<details class="grp dt"><summary>([^<(]+) \((\d+)\)</summary>', blk)):
        lbl = m.group(1)
        seg = blk[m.end():]
        stop = seg.find('</details>')
        body = seg[:stop] if stop > 0 else seg
        real = len(re.findall(r'data-mu="m-', body))
        blk = blk[:m.start()] + '<details class="grp dt"><summary>%s (%d)</summary>' % (lbl, real) + blk[m.end():]
    tot = len(re.findall(r'data-mu="m-', blk))
    blk = re.sub(r'(<details class="grp"><summary>المباريات \()\d+(\))', r'\g<1>%d\2' % tot, blk)
    out = s[:i] + blk + s[end:]
    if added and not dry:
        open(path, 'w', encoding='utf-8').write(out)
    print('%s stage %d: %d card(s) %s' % (page, sid, added, 'added' if not dry else 'would be added'))


if __name__ == '__main__':
    main()
