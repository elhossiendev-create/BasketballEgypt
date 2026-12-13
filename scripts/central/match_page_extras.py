#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extra blocks on a match page, every number read from the database.

Owner request (via Main, 2026-12-13) on a match page:
  1. the group table inside the match page, the two teams marked, link to the full table
  2. each team's next match, above the older meetings
  3. the rest of that day's results in the same tournament, each opening its own page
  4. the team pages line carries both teams and the same links as the cards above

Rules: the database is the only source; a section with no data is dropped (never printed
empty); nothing is invented (a match page link is written only when the file exists).
Idempotent: the block sits between <!--MPX:start--> and <!--MPX:end--> and is rebuilt.

Usage:
    python3 match_page_extras.py ROOT --id 4852 [--id 4853] [--dry]
    python3 match_page_extras.py ROOT --all [--dry]
"""
import html
import os
import re
import sqlite3
import sys
from datetime import date
from urllib.parse import quote

ROOT = '/tmp/gm'
DB = os.environ.get('DB', '/home/sandbox/basketball/central/multi_v3.db')
WEEK = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
       'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
E = lambda s: html.escape(s or '', quote=False)
HL = 'background:#FFF4E8;font-weight:800'
START, END = '<!--MPX:start-->', '<!--MPX:end-->'
SITE = 'https://egybasketball.com'
# the site's own WhatsApp channel, the one already linked in every page footer (scripts/central/wa_channel.py)
WA_CHANNEL = 'https://whatsapp.com/channel/0029VbEI2bnEAKWAJflsKr16'
WA_SVG = ("<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'>"
          "<path d='M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.4 1.3 4.8L2 22l5.4-1.3c1.3.7 2.9 1.1 4.6 1.1 "
          "5.5 0 10-4.5 10-10S17.5 2 12 2Zm0 18.2c-1.6 0-3-.4-4.3-1.2l-.3-.2-3.2.8.9-3.1-.2-.3A8.2 "
          "8.2 0 0 1 12 3.8c4.5 0 8.2 3.7 8.2 8.2s-3.7 8.2-8.2 8.2Z'/></svg>")


# a video approved for one match page: {match_id: (file in video/, caption)}
VIDEOS = {
    4873: ('wbla-2026-ahly-fba-2026-12-13.mp4',
           'ملخص ماتش الأهلي × فريندز باسكت بول (FBA) — بطولة إفريقيا للأندية سيدات'),
}


# a visible status line for a match the database has no result for (owner, 13 Dec 2026):
# an abandoned or postponed game is never shown as a result, and never as a walkover.
STATUS_NOTE = {
    4250: 'لم تكتمل المباراة — بانتظار قرار لجنة المسابقات',
    4236: 'لم تكتمل المباراة بسبب الأمطار',
    4246: 'المباراة اتأجلت بسبب الأمطار',
}


def norm_name(x):
    x = (x or '').strip()
    if x.endswith(' النادي'):
        x = x[:-len(' النادي')].strip()
    return x


def ar_date(iso):
    if not iso:
        return ''
    y, m, d = (int(x) for x in iso[:10].split('-'))
    return '%s %d %s %d' % (WEEK[date(y, m, d).weekday()], d, MON[m - 1], y)


def page_ok(path):
    return os.path.exists(path)


def team_links(s):
    """The two team links the page itself shows in its score card: [(slug, name), (slug, name)]."""
    m = re.search(r'<div class="vs">(.*?)</div>', s, re.S)
    if not m:
        return []
    out = []
    for href, name in re.findall(r'<a class="tl" href="([^"#]+)">(.*?)</a>', m.group(1), re.S):
        out.append((href, html.unescape(re.sub('<[^>]+>', '', name)).strip()))
    return out


def team_page(db, tid, slug_by_team):
    """A team page link, only when the file exists: this match's own card first, then the tables."""
    if tid in slug_by_team and page_ok(os.path.join(ROOT, 'p', slug_by_team[tid])):
        return slug_by_team[tid]
    r = db.execute('select page_slug from fixtures_team_link where team_id=?', (tid,)).fetchone()
    if r and r[0] and page_ok(os.path.join(ROOT, 'p', r[0])):
        return r[0]
    r = db.execute("select page_slug from team_page_link where team_id=? and lang='ar'", (tid,)).fetchone()
    if r and r[0] and page_ok(os.path.join(ROOT, 'p', r[0])):
        return r[0]
    return None


def tlink(db, tid, name, slug_by_team):
    slug = team_page(db, tid, slug_by_team)
    return '<a class="tl" href="%s">%s</a>' % (slug, E(name)) if slug else E(name)


def card(mid, a_id, a, b_id, b, db, slug_by_team, done, sa=None, sb=None, head='', tail=''):
    """A match card in the site's own markup (same classes as the day pages)."""
    href = 'm-%d.html' % mid
    link = '<a href="%s">%s</a>' % (href, head) if page_ok(os.path.join(ROOT, 'p', href)) else head
    if done:
        vs = ('<span class="tb">%s<b class="sv">%d</b></span><span class="vsm">–</span>'
              '<span class="tb">%s<b class="sv">%d</b></span>'
              % (tlink(db, a_id, a, slug_by_team), sa, tlink(db, b_id, b, slug_by_team), sb))
    else:
        vs = '%s <span class="vsm">×</span> %s' % (tlink(db, a_id, a, slug_by_team),
                                                   tlink(db, b_id, b, slug_by_team))
    return ('<div class="mc%s" data-mu="%s"><small>%s</small><div class="vs">%s</div>'
            '<small>%s</small></div>'
            % (' done' if done else '', href, link, vs, tail))


def build(db, mid, today):
    m = db.execute("""select m.id, m.match_date, m.score_a, m.score_b, m.status, m.group_id,
                             m.tournament_id, m.stage_id, m.team_a_id, m.team_b_id,
                             ta.name_ar a, tb.name_ar b,
                             t.name_ar tour, s.name_ar stage, g.name_ar grp
                      from matches m
                      join teams ta on ta.id = m.team_a_id
                      join teams tb on tb.id = m.team_b_id
                      left join tournaments t on t.id = m.tournament_id
                      left join stages s on s.id = m.stage_id
                      left join groups g on g.id = m.group_id
                      where m.id = ?""", (mid,)).fetchone()
    if not m:
        return None, 'not in the database'
    path = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    if not page_ok(path):
        return None, 'no page'
    s = open(path, encoding='utf-8', errors='ignore').read()
    own = team_links(s)
    slug_by_team = {}
    if len(own) >= 2 and norm_name(own[0][1]) == norm_name(m['a']) and norm_name(own[1][1]) == norm_name(m['b']):
        slug_by_team[m['team_a_id']] = own[0][0]
        slug_by_team[m['team_b_id']] = own[1][0]
    else:
        own = []

    out = []

    # 0b) a status line for a match with no result
    if mid in STATUS_NOTE:
        out.append('<p style="margin:10px 0;background:#FFF4E8;border:1px solid #E8590C;'
                   'border-radius:10px;padding:8px 12px;font-size:14px;font-weight:700">%s</p>'
                   % E(STATUS_NOTE[mid]))

    # 0a) the match video, right under the result
    if mid in VIDEOS:
        vfile, vcap = VIDEOS[mid]
        if os.path.exists(os.path.join(ROOT, 'video', vfile)):
            out.append('<div style="margin:12px 0">'
                       '<video controls preload="metadata" playsinline '
                       'style="width:100%%;border-radius:12px;background:#000;display:block" '
                       'src="%s/video/%s"></video>'
                       '<div style="font-size:13px;color:#555;margin-top:6px">%s</div></div>'
                       % (SITE, vfile, E(vcap)))

    # 0) the two buttons, right under the result
    href = '%s/p/m-%d.html' % (SITE, mid)
    if m['status'] == 'finished' and m['score_a'] is not None and m['score_b'] is not None:
        text = '%s %d مقابل %d %s — %s | Egy Basketball %s' % (
            m['a'], m['score_a'], m['score_b'], m['b'], ar_date(m['match_date']), href)
        share_label = 'شارك النتيجة على واتساب'
    elif m['status'] == 'scheduled':
        text = '%s × %s — %s | Egy Basketball %s' % (m['a'], m['b'], ar_date(m['match_date']), href)
        share_label = 'شارك الماتش على واتساب'
    else:
        text = share_label = None
    btn = ('display:inline-flex;align-items:center;justify-content:center;gap:8px;'
           'flex:1 1 45%;min-width:150px;padding:12px 14px;border-radius:999px;'
           'font-weight:800;font-size:15px;line-height:1;text-decoration:none')
    follow = ('<a href="%s" target="_blank" rel="noopener" style="%s;background:#25D366;color:#08301a">'
              '%s<span>تابع نتايج الماتشات على واتساب</span></a>' % (WA_CHANNEL, btn, WA_SVG))
    share = ''
    if share_label:
        share = ('<a href="https://wa.me/?text=%s" target="_blank" rel="noopener" '
                 'style="%s;background:#fff;border:2px solid #25D366;color:#0b6b3a">%s<span>%s</span></a>'
                 % (quote(text), btn, WA_SVG, share_label))
    if follow or share:
        out.append('<div style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0">%s%s</div>'
                   % (follow, share))

    # 1) the group table, with the two teams marked
    rows = []
    if m['group_id']:
        rows = db.execute("""select s.team_id, t.name_ar, s.played, s.wins, s.losses, s.pts, s.rank
                             from standings s join teams t on t.id = s.team_id
                             where s.group_id = ?
                             order by coalesce(s.rank, 99), coalesce(s.pts, 0) desc""",
                          (m['group_id'],)).fetchall()
    if rows:
        two = {m['team_a_id'], m['team_b_id']}
        trs = []
        for r in rows:
            hl = HL if r['team_id'] in two else ''
            trs.append('<tr style="%s"><td style="padding:7px 4px">%s</td><td style="padding:7px 4px">%s</td>'
                       '<td style="padding:7px 4px">%s</td><td style="padding:7px 4px">%s</td>'
                       '<td style="padding:7px 4px">%s</td><td style="padding:7px 4px"><b>%s</b></td></tr>'
                       % (hl, r['rank'] or '', tlink(db, r['team_id'], r['name_ar'], slug_by_team),
                          r['played'] if r['played'] is not None else '',
                          r['wins'] if r['wins'] is not None else '',
                          r['losses'] if r['losses'] is not None else '',
                          r['pts'] if r['pts'] is not None else ''))
        full = 'g-%d.html' % m['group_id']
        more = ('<p style="margin:8px 0"><a href="%s">الجدول الكامل والنتائج</a></p>' % full
                if page_ok(os.path.join(ROOT, 'p', full)) else '')
        out.append('<h2 style="font-size:18px;margin:10px 0 6px">ترتيب %s</h2>'
                   '<div style="overflow-x:auto"><table style="width:100%%;border-collapse:collapse;font-size:15px">'
                   '<tr style="background:#f7f7f7"><th style="padding:6px 4px">#</th><th style="padding:6px 4px">الفريق</th>'
                   '<th style="padding:6px 4px">لعب</th><th style="padding:6px 4px">فوز</th>'
                   '<th style="padding:6px 4px">خسارة</th><th style="padding:6px 4px">نقاط</th></tr>%s</table></div>%s'
                   % (E(m['grp'] or 'المجموعة'), ''.join(trs), more))

    # 2) each team's next match
    cards = []
    for tid, tname in ((m['team_a_id'], m['a']), (m['team_b_id'], m['b'])):
        nx = db.execute("""select m.id, m.match_date, m.match_time, m.team_a_id, m.team_b_id,
                                  ta.name_ar a, tb.name_ar b, t.name_ar tour
                           from matches m
                           join teams ta on ta.id = m.team_a_id
                           join teams tb on tb.id = m.team_b_id
                           left join tournaments t on t.id = m.tournament_id
                           where (m.team_a_id = ? or m.team_b_id = ?) and m.id != ?
                             and m.status = 'scheduled' and m.match_date >= ?
                           order by m.match_date, m.id limit 1""", (tid, tid, mid, today)).fetchone()
        if not nx:
            continue
        cards.append(card(nx['id'], nx['team_a_id'], nx['a'], nx['team_b_id'], nx['b'], db, slug_by_team,
                          False, head='%s — الماتش الجاي' % E(tname),
                          tail='%s | %s%s' % (E(nx['tour'] or ''), ar_date(nx['match_date']),
                                              ' | ' + E(nx['match_time']) if nx['match_time'] else '')))
    if cards:
        out.append('<h2 style="font-size:18px;margin:14px 0 6px">الماتش الجاي</h2>'
                   '<div style="border:2px solid #E8590C;border-radius:12px;padding:8px">%s</div>'
                   % ''.join(cards))

    # 3) the rest of that day's results in the same tournament
    day = db.execute("""select m.id, m.team_a_id, m.team_b_id, ta.name_ar a, tb.name_ar b,
                               m.score_a, m.score_b, s.name_ar stage
                        from matches m
                        join teams ta on ta.id = m.team_a_id
                        join teams tb on tb.id = m.team_b_id
                        left join stages s on s.id = m.stage_id
                        where m.match_date = ? and m.tournament_id = ? and m.id != ?
                          and m.status = 'finished' and m.score_a is not null and m.score_b is not null
                        order by (m.stage_id = ?) desc, m.id limit 5""",
                     (m['match_date'], m['tournament_id'], mid, m['stage_id'])).fetchall()
    if day:
        out.append('<h2 style="font-size:18px;margin:14px 0 6px">باقي نتايج اليوم — %s</h2>%s'
                   % (E(m['tour'] or ''), ''.join(
                       card(r['id'], r['team_a_id'], r['a'], r['team_b_id'], r['b'], db, slug_by_team, True,
                            r['score_a'], r['score_b'],
                            head='%s | %s' % (E(r['stage'] or m['tour'] or ''), ar_date(m['match_date'])),
                            tail='<span class="fin">انتهت</span>') for r in day)))

    if not out:
        return None, 'nothing to show'
    body = ('%s<div style="margin-top:14px;border-top:1px solid #f2d9bf;padding-top:6px">%s</div>%s'
            % (START, ''.join(out), END))
    return body, own, m


def fix_team_line(s, own):
    """The see-also team-pages line: both teams, with the same links the cards above use."""
    m = re.search(r'<li>صفحات الفرق:.*?</li>', s, re.S)
    if not m or len(own) < 2:
        return s, False
    items = '، '.join('<a href="%s">%s</a>' % (h, E(n)) for h, n in own)
    new = '<li>صفحات الفرق: %s</li>' % items
    if new == m.group(0):
        return s, False
    return s[:m.start()] + new + s[m.end():], True


def one(db, mid, today, dry):
    body, own, m = (None, None, None)
    res = build(db, mid, today)
    if res[0] is not None:
        body, own, m = res
    else:
        reason = res[1] if len(res) > 1 else ''
        # still fix the team-pages line when the page exists
        path = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
        if not page_ok(path):
            return 0, 'm-%d: %s' % (mid, reason)
        s = open(path, encoding='utf-8', errors='ignore').read()
        s2, fixed = fix_team_line(s, team_links(s))
        if fixed and not dry:
            open(path, 'w', encoding='utf-8').write(s2)
        return (1 if fixed else 0), 'm-%d: no block (%s)%s' % (mid, reason, ', team line fixed' if fixed else '')
    path = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    s = open(path, encoding='utf-8', errors='ignore').read()
    s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    anchor = s.find('<div class="seealso"')
    if anchor < 0:
        anchor = s.find('<p><a href="matches.html">')
    if anchor < 0:
        return 0, 'm-%d: no insertion point' % mid
    s = s[:anchor] + body + s[anchor:]
    s, fixed = fix_team_line(s, own)
    if not dry:
        open(path, 'w', encoding='utf-8').write(s)
    return 1, 'm-%d: block %d bytes%s' % (mid, len(body), ', team line fixed' if fixed else '')


def main():
    global ROOT
    args = sys.argv[1:]
    if args and not args[0].startswith('-'):
        ROOT = args.pop(0).rstrip('/')
    dry = '--dry' in args
    ids = [int(args[i + 1]) for i, a in enumerate(args) if a == '--id']
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    today = date.today().isoformat()
    if '--all' in args:
        ids = [r[0] for r in db.execute('select id from matches order by id')]
    if not ids:
        print('usage: match_page_extras.py ROOT --id N [--id N] [--all] [--dry]')
        return 2
    n = 0
    for mid in ids:
        changed, note = one(db, mid, today, dry)
        n += changed
        if changed or len(ids) < 5:
            print(note)
    print('pages changed %d of %d%s' % (n, len(ids), ' (dry run)' if dry else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
