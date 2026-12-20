# -*- coding: utf-8 -*-
"""Keep a merged tournament page's stage bar and intro line honest, from the database.

The stage bar (<a class="pv-step" href="#stN">) and the intro paragraph ("N مباراة في M مراحل، من ... إلى ...")
are written once by tournament_accordion.py and are not rebuilt by the nightly cairo_comp_gen.py, so they go
stale as soon as matches are added, moved between stages or played. Owner rule (via Main 20 Dec 2026):
a stage reads «انتهت» only when every match is finished and «جارية» while any match is still to come.

Usage: accordion_bar_fix.py ROOT PAGE TOURNAMENT_ID [--dry]
"""
import datetime, html, io, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MO = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_date(d):
    x = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[x.weekday()], x.day, MO[x.month - 1], x.year)


def plural(n, one, few, many):
    return one if n == 1 else (few if 2 <= n <= 10 else many)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    root = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
    if args and args[0].startswith('/'):
        args = args[1:]
    page, tid = args[0], int(args[1])
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    stages = db.execute("select id,name_ar from stages where tournament_id=? order by ordinal", (tid,)).fetchall()
    stats = {}
    for st in stages:
        rows = db.execute("select team_a_id,team_b_id,status,match_date from matches where stage_id=?", (st['id'],)).fetchall()
        if not rows:
            continue
        fin = sum(1 for r in rows if r['status'] == 'finished')
        teams = {r['team_a_id'] for r in rows} | {r['team_b_id'] for r in rows}
        teams.discard(None)
        if fin == len(rows):
            state, col = 'انتهت', '#2e7d32'
        elif fin:
            state, col = 'جارية', '#E8590C'
        else:
            state, col = '', '#6b7280'
        stats[st['id']] = dict(total=len(rows), teams=len(teams), state=state, col=col)

    path = '%s/%s' % (root, page)
    s = io.open(path, encoding='utf8').read()
    orig = s
    for sid, d in stats.items():
        pat = re.compile(r'(<a class="pv-step" href="#st%d" style="border-color:)[^"]*("><b>[^<]*</b><small>)([^<]*)(</small><i style="color:)[^"]*(">)([^<]*)</i></a>' % sid)
        small = '%d %s · %d %s' % (d['teams'], plural(d['teams'], 'فريق', 'فرق', 'فريقًا'),
                                   d['total'], plural(d['total'], 'مباراة', 'مباريات', 'مباراة'))
        s = pat.sub(lambda m: m.group(1) + d['col'] + m.group(2) + small + m.group(4) + d['col'] + m.group(5) + (d['state'] or '&nbsp;') + '</i></a>', s, count=1)

    tot = sum(d['total'] for d in stats.values())
    allrows = db.execute("""select m.match_date,m.team_a_id,m.team_b_id from matches m join stages st on st.id=m.stage_id
                            where st.tournament_id=? and m.match_date is not null""", (tid,)).fetchall()
    if allrows:
        dates = sorted(r['match_date'] for r in allrows)
        teams = {r['team_a_id'] for r in allrows} | {r['team_b_id'] for r in allrows}
        teams.discard(None)
        tn = db.execute("select t.name_ar,se.label from tournaments t join seasons se on se.id=t.season_id where t.id=?", (tid,)).fetchone()
        intro = ('<b>%s</b> — %d %s في %d %s، من %s إلى %s، بمشاركة %d %s (موسم %s).'
                 % (html.escape(tn[0]), tot, plural(tot, 'مباراة', 'مباريات', 'مباراة'),
                    len(stats), plural(len(stats), 'مرحلة', 'مراحل', 'مراحل'),
                    ar_date(dates[0]), ar_date(dates[-1]),
                    len(teams), plural(len(teams), 'فريق', 'فرق', 'فريقًا'), tn[1]))
        s = re.sub(r'<b>[^<]*</b> — \d+ مباراة[^<]*\(موسم [^)]*\)\.', intro, s, count=1)
        card = re.compile(r'(<span>المباريات</span><b>)\d+(</b></div></div>)')
        s = card.sub(lambda m: m.group(1) + str(tot) + m.group(2), s, count=1)

    if s != orig and not dry:
        io.open(path, 'w', encoding='utf8').write(s)
    print('accordion_bar_fix: %s tournament %d -> %s%s' % (page, tid, ' '.join('%d:%d/%s' % (k, v['total'], v['state'] or '-') for k, v in sorted(stats.items())), ' (dry)' if dry else ''))


if __name__ == '__main__':
    main()
