#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الدور النهائي — ناشئات ١٤ إسكندرية: المرحلة النهائية تبقى مرحلة واحدة (٦ ماتشات) + جدول ترتيب مطابق لبوستر المنطقة.

Owner via Main (23 Dec 2026): move 5310 and 5311 into stage 288 «الدورة المجمعة الأولى», rename 288 to
«الدور النهائي — الدورة المجمعة الأولى», switch its standings on, and show the official zone table
(played/won/lost/for/against/diff/points, 2 per win + 1 per loss) on the stage page and on the
competition page. Refuses to write anything when the computed table differs from the poster.

Usage: alex_u14g_final_round.py ROOT [--apply]
Run AFTER stage_hub.py, which rebuilds p/st-288.html from the DB.
"""
import html, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
STAGE = 288
OLD_STAGE = 282
MOVE = (5310, 5311)
NEW_NAME = 'الدور النهائي — الدورة المجمعة الأولى'
POSTER = {  # official zone poster, 23 Dec 2026
    'سموحة أ': (3, 3, 0, 235, 107, 6),
    'سبورتنج أ': (3, 1, 2, 168, 185, 4),
    'الجيش أ': (3, 1, 2, 149, 193, 4),
    'الاتحاد السكندري أ': (3, 1, 2, 149, 216, 4),
}
E = lambda s: html.escape(str(s), quote=True)
EN_NAME = {}

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def table():
    T = {}
    rows = c.execute("""select ta.name_ar a, tb.name_ar b, m.score_a x, m.score_b y, m.is_walkover wo
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where (m.stage_id=? or m.id in (5310,5311)) and m.status='finished' and m.score_a is not null""", (STAGE,)).fetchall()
    for r in rows:
        a, b, x, y = r['a'], r['b'], r['x'], r['y']
        for t, f, ag in ((a, x, y), (b, y, x)):
            d = T.setdefault(t, dict(p=0, w=0, l=0, f=0, a=0, pts=0))
            d['p'] += 1; d['f'] += f; d['a'] += ag
        if x > y:
            T[a]['w'] += 1; T[a]['pts'] += 2; T[b]['l'] += 1; T[b]['pts'] += 0 if r['wo'] else 1
        else:
            T[b]['w'] += 1; T[b]['pts'] += 2; T[a]['l'] += 1; T[a]['pts'] += 0 if r['wo'] else 1
    order = sorted(T.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['f'] - kv[1]['a']), -kv[1]['f']))
    return order


def check(order):
    bad = []
    for name, d in order:
        got = (d['p'], d['w'], d['l'], d['f'], d['a'], d['pts'])
        if POSTER.get(name) != got:
            bad.append((name, got, POSTER.get(name)))
    if len(order) != len(POSTER):
        bad.append(('team count', len(order), len(POSTER)))
    return bad


def load_en_names():
    try:
        for r in c.execute("select t.name_ar a, n.name_en e from teams t join names_en n on n.kind='team' and n.id=t.id where n.name_en is not null and n.name_en!=''"):
            EN_NAME[r['a']] = r['e']
    except Exception:
        pass


def rows_html(order, en=False):
    out = []
    for i, (name, d) in enumerate(order, 1):
        diff = d['f'] - d['a']
        out.append('<tr><td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:700">%s</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee" dir="ltr">%+d</td>'
                   '<td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:700">%d</td></tr>'
                   % (i, E(EN_NAME.get(name, name) if en else name), d['p'], d['w'], d['l'], d['f'], d['a'], diff, d['pts']))
    return ''.join(out)


def block(order, en=False):
    if en:
        head = ('<h3 style="color:#1B2A41;margin:14px 0 6px">Final round — first round robin</h3>'
                '<div class="tw"><table dir="ltr" style="width:100%;border-collapse:collapse;font-size:14px">'
                '<thead><tr><th style="padding:7px 10px;background:#1B2A41;color:#fff">#</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">Team</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">P</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">W</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">L</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">PF</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">PA</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">+/-</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">Pts</th></tr></thead><tbody>'
                + rows_html(order, en) + '</tbody></table></div>'
                '<p style="color:#666;font-size:13px">Source: official Alexandria Zone standings poster (final round, U14 girls). Two points for a win, one for a loss.</p>')
    else:
        head = ('<h3 style="color:#1B2A41;margin:14px 0 6px">الدور النهائي — الدورة المجمعة الأولى</h3>'
                '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
                '<thead><tr><th style="padding:7px 10px;background:#1B2A41;color:#fff">#</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">الفريق</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">لعب</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">فوز</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">خسارة</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">له</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">عليه</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">الفارق</th>'
                '<th style="padding:7px 10px;background:#1B2A41;color:#fff">النقاط</th></tr></thead><tbody>'
                + rows_html(order) + '</tbody></table></div>'
                '<p style="color:#666;font-size:13px">المصدر: جدول منطقة الإسكندرية الرسمي (الدور النهائي — مرحلة ١٤ سنة ناشئات). الفوز بنقطتين والخسارة بنقطة واحدة.</p>')
    return '<!--ALEXU14G-RR-->' + head + '<!--/ALEXU14G-RR-->'


def insert_block(path, blk, anchors):
    s = open(path, encoding='utf8').read()
    if '<!--ALEXU14G-RR-->' in s:
        s = re.sub(r'<!--ALEXU14G-RR-->.*?<!--/ALEXU14G-RR-->', blk, s, flags=re.S)
    else:
        done = False
        for a in anchors:
            i = s.find(a)
            if i > 0:
                s = s[:i] + blk + s[i:]
                done = True
                break
        if not done:
            i = s.find('post-body entry-content')
            j = s.find('>', i) + 1 if i > 0 else -1
            if j <= 0:
                return False
            s = s[:j] + blk + s[j:]
    open(path, 'w', encoding='utf8').write(s)
    return True


load_en_names()
order = table()
bad = check(order)
if bad:
    print('REFUSED — computed table does not match the poster:', bad)
    sys.exit(1)
print('table matches the poster:', [(n, d['p'], d['w'], d['l'], d['f'], d['a'], d['pts']) for n, d in order])

if APPLY:
    c.execute("update matches set stage_id=? where id in (%s) and stage_id=?" % ','.join('?' * len(MOVE)),
              (STAGE,) + MOVE + (OLD_STAGE,))
    c.execute("update stages set name_ar=?, has_standings=1 where id=?", (NEW_NAME, STAGE))
    c.commit()
    print('db: matches moved, stage renamed, standings flag on')

    blk_ar = block(order)
    blk_en = block(order, en=True)
    for p, b, anchors in (
        (ROOT + '/p/st-288.html', blk_ar, ('<h2>المباريات</h2>',)),
        (ROOT + '/en/p/st-288.html', blk_en, ('<h2>Matches</h2>', '<h2>المباريات</h2>')),
        (ROOT + '/p/c-alex-u14-girls.html', blk_ar, ('<span id="results"></span>',)),
    ):
        if os.path.exists(p):
            print('page', os.path.basename(p), 'block', insert_block(p, b, anchors))
        else:
            print('missing', p)

    # stage label on the two moved match pages (AR + EN) — the page title/breadcrumb carry the stage name
    OLD_LABELS = ('الدور النهائي 2026/2027', 'الدور النهائي — الدورة المجمعة الأولى 2026/2027')
    for mid in MOVE:
        for pth in (ROOT + '/p/m-%d.html' % mid, ROOT + '/en/p/m-%d.html' % mid):
            if not os.path.exists(pth):
                continue
            t = open(pth, encoding='utf8').read()
            if OLD_LABELS[0] in t:
                open(pth, 'w', encoding='utf8').write(t.replace(OLD_LABELS[0], OLD_LABELS[1]))
                print('label fixed', os.path.basename(pth))

    # stage 282 is now empty: keep its URL alive with a redirect to the merged round
    red = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
           '<meta http-equiv="refresh" content="0;url=st-%d.html">'
           '<link rel="canonical" href="https://egybasketball.com/p/st-%d.html">'
           '<meta name="robots" content="noindex">'
           '<title>%s</title></head><body>'
           '<p><a href="st-%d.html">%s</a></p></body></html>'
           % (STAGE, STAGE, E(NEW_NAME), STAGE, E(NEW_NAME)))
    rp = ROOT + '/p/st-%d.html' % OLD_STAGE
    open(rp, 'w', encoding='utf8').write(red)
    print('redirect', os.path.basename(rp), '->', 'st-%d.html' % STAGE)

    # competition page: merge the two stage blocks into one (282 is empty now)
    cp = ROOT + '/p/c-alex-u14-girls.html'
    if os.path.exists(cp):
        s = open(cp, encoding='utf8').read()
        b282 = re.search(r'<details class="pv-stg"[^>]*id="st%d"[^>]*>.*?</details>' % OLD_STAGE, s, re.S)
        b288 = re.search(r'<details class="pv-stg"[^>]*id="st%d"[^>]*>.*?</details>' % STAGE, s, re.S)
        if b282 and b288:
            inner = b282.group(0)
            cards = inner[inner.find('</summary>') + len('</summary>'):inner.rfind('</details>')]
            blk = b288.group(0)
            blk2 = blk.replace('</summary>', '</summary>' + cards, 1)
            blk2 = blk2.replace('<span>الدورة المجمعة الأولى</span>', '<span>%s</span>' % E(NEW_NAME), 1)
            blk2 = re.sub(r'(<small[^>]*>)[^<]*(</small>)', r'\g<1>%d مباريات\g<2>' % len(MOVE) + '', blk2, count=1)
            s = s.replace(blk, blk2, 1)
            s = s.replace(inner, '', 1)
            open(cp, 'w', encoding='utf8').write(s)
            print('comp page: merged stage blocks, 282 removed')
        else:
            print('comp page: nothing to merge (282=%s 288=%s)' % (bool(b282), bool(b288)))

    # make sure the merged block's summary reads right even when the merge already happened
    cp2 = ROOT + '/p/c-alex-u14-girls.html'
    if os.path.exists(cp2):
        s = open(cp2, encoding='utf8').read()
        b = re.search(r'<details class="pv-stg"[^>]*id="st%d"[^>]*>.*?</details>' % STAGE, s, re.S)
        if b:
            blk = b.group(0)
            ncards = len(re.findall(r'class="mc', blk))
            teams = len(set(re.findall(r'class="tl" href="(t-[^"]+)"', blk)))
            summ_end = blk.find('</summary>')
            new_summary = ('<summary><span>%s</span><small style="color:#2e7d32">انتهت · %d فرق · %d مباريات</small></summary>'
                           % (E(NEW_NAME), teams, ncards))
            open_tag = blk[:blk.find('>') + 1]
            blk2 = open_tag + new_summary + blk[summ_end + len('</summary>'):]
            if blk2 != blk:
                open(cp2, 'w', encoding='utf8').write(s.replace(blk, blk2, 1))
                print('comp page: summary ->', teams, 'teams', ncards, 'matches')
