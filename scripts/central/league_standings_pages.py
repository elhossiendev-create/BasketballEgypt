#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standalone standings page per competition (AR + EN), one table per stage (or per group inside
a stage), plus the latest results. Built from the database only. Owner request via Main 16 Dec 2026.
Usage: league_standings_pages.py ROOT [--only SLUG]
"""
import io, os, re, sqlite3, sys, html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ONLY = None
if '--only' in sys.argv:
    ONLY = sys.argv[sys.argv.index('--only') + 1]
DB = '/tmp/central/multi_v3.db'
BASE = 'https://egybasketball.com'
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
q = lambda s, p=(): [dict(r) for r in db.execute(s, p).fetchall()]
E = lambda s: html.escape(str(s or ''), quote=False)

PAGES = [
    dict(tid=53, slug='standings-murtabit', en='en-standings-murtabit',
         ar_title='ترتيب دوري المرتبط كرة سلة 2026 — جدول كل مرحلة | Egy Basketball',
         ar_h1='ترتيب دوري المرتبط كرة سلة 2026',
         ar_desc='ترتيب دوري المرتبط كرة سلة 2026: جدول كل مرحلة من مراحل البطولة، مع آخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جداول ترتيب دوري المرتبط رجال لموسم ٢٠٢٦/٢٠٢٧، مرحلة مرحلة، وكل جدول بيحسب نتايج مرحلته بس.',
         en_title='Egyptian Murtabit Basketball League Standings 2026 | Egy Basketball',
         en_h1='Egyptian Murtabit Basketball League Standings 2026',
         en_desc='Murtabit basketball league standings 2026: one table per stage with the latest results, team and match links, updated after every round.',
         en_intro='Murtabit league tables for the 2026-2027 season, stage by stage, each table built from that stage results only.'),
    dict(tid=121, slug='standings-premier-b-men', en='en-standings-premier-b-men',
         ar_title='ترتيب دوري الممتاز ب لكرة السلة 2026 — رجال | Egy Basketball',
         ar_h1='ترتيب دوري الممتاز ب لكرة السلة 2026',
         ar_desc='ترتيب دوري الممتاز ب لكرة السلة 2026 رجال: الجدول الكامل وآخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جدول ترتيب دوري الممتاز ب رجال لموسم ٢٠٢٦/٢٠٢٧، محسوب من نتايج الماتشات المنتهية.',
         en_title='Egyptian Premier B Basketball League Standings 2026 (Men) | Egy Basketball',
         en_h1='Egyptian Premier B Basketball League Standings 2026',
         en_desc='Premier B basketball league standings 2026 for men: the full table, the latest results and team and match links, updated after every round.',
         en_intro='The Premier B men table for the 2026-2027 season, built from the finished matches.'),
    dict(tid=52, slug='standings-premier-b-women', en='en-standings-premier-b-women',
         ar_title='ترتيب دوري الممتاز ب سيدات 2026 — كرة السلة | Egy Basketball',
         ar_h1='ترتيب دوري الممتاز ب سيدات 2026',
         ar_desc='ترتيب دوري الممتاز ب سيدات 2026 في كرة السلة: جداول المجموعات وآخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جداول ترتيب دوري الممتاز ب سيدات لموسم ٢٠٢٦/٢٠٢٧، محسوبة من نتايج الماتشات المنتهية.',
         en_title='Egyptian Premier B Women Basketball Standings 2026 | Egy Basketball',
         en_h1='Egyptian Premier B Women Basketball Standings 2026',
         en_desc='Premier B women basketball standings 2026: group tables, the latest results and team and match links, updated after every round.',
         en_intro='Premier B women tables for the 2026-2027 season, built from the finished matches.'),
    dict(tid=51, slug='standings-first-division-men', en='en-standings-first-division-men',
         ar_title='ترتيب دوري الدرجة الأولى لكرة السلة 2026 — رجال | Egy Basketball',
         ar_h1='ترتيب دوري الدرجة الأولى لكرة السلة 2026',
         ar_desc='ترتيب دوري الدرجة الأولى لكرة السلة 2026 رجال: جداول المجموعات وآخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جداول ترتيب دوري الدرجة الأولى رجال لموسم ٢٠٢٦/٢٠٢٧، محسوبة من نتايج الماتشات المنتهية.',
         en_title='Egyptian First Division Basketball Standings 2026 (Men) | Egy Basketball',
         en_h1='Egyptian First Division Basketball Standings 2026',
         en_desc='First Division basketball standings 2026 for men: group tables, the latest results and team and match links, updated after every round.',
         en_intro='First Division men tables for the 2026-2027 season, built from the finished matches.'),
    dict(tid=119, slug='standings-first-division-women', en='en-standings-first-division-women',
         ar_title='ترتيب دوري الدرجة الأولى سيدات 2026 — كرة السلة | Egy Basketball',
         ar_h1='ترتيب دوري الدرجة الأولى سيدات 2026',
         ar_desc='ترتيب دوري الدرجة الأولى سيدات 2026 في كرة السلة: جداول المجموعات وآخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جداول ترتيب دوري الدرجة الأولى سيدات لموسم ٢٠٢٦/٢٠٢٧، محسوبة من نتايج الماتشات المنتهية.',
         en_title='Egyptian First Division Women Basketball Standings 2026 | Egy Basketball',
         en_h1='Egyptian First Division Women Basketball Standings 2026',
         en_desc='First Division women basketball standings 2026: group tables, the latest results and team and match links, updated after every round.',
         en_intro='First Division women tables for the 2026-2027 season, built from the finished matches.'),
    dict(tid=119, slug='standings-first-women', en='en-standings-first-women',
         ar_title='ترتيب دوري الدرجة الأولى سيدات 2026 — كرة السلة | Egy Basketball',
         ar_h1='ترتيب دوري الدرجة الأولى سيدات 2026',
         ar_desc='ترتيب دوري الدرجة الأولى سيدات 2026 في كرة السلة: جداول المجموعات وآخر النتايج وروابط الفرق والماتشات، وبيتحدث بعد كل جولة.',
         ar_intro='جداول ترتيب دوري الدرجة الأولى سيدات لموسم ٢٠٢٦/٢٠٢٧، محسوبة من نتايج الماتشات المنتهية.',
         en_title='Egyptian First Division Women Basketball Standings 2026 | Egy Basketball',
         en_h1='Egyptian First Division Women Basketball Standings 2026',
         en_desc='First Division women basketball standings 2026: group tables, the latest results and team and match links, updated after every round.',
         en_intro='First Division women tables for the 2026-2027 season, built from the finished matches.'),
]

def team_link(tid, name_en=False):
    r = q("select name_ar, name_en, slug, team_code from teams where id=?", (tid,))
    if not r: return E('?'), ''
    t = r[0]
    name = (t['name_en'] or t['name_ar']) if name_en else t['name_ar']
    page = ('t-%s.html' % t['slug']) if t['slug'] else ('t-%s.html' % (t['team_code'] or '').lower())
    return E(name), (page if os.path.exists(ROOT + '/p/' + page) else '')

def tables_for(t):
    out = []
    stored = q("""select st.team_id, st.played, st.wins, st.losses, st.pf, st.pa, st.diff, st.pts, st.rank,
                         g.name_ar gname, g.ordinal gord, s.name_ar sname, s.ordinal sord, s.id sid
                  from standings st join groups g on g.id=st.group_id join stages s on s.id=g.stage_id
                  where s.tournament_id=? and coalesce(st.withdrawn,0)=0
                  order by s.ordinal, s.id, g.ordinal, g.id, coalesce(st.rank, 999), st.pts desc""", (t,))
    if stored:
        cur = None
        for r in stored:
            key = (r['sid'], r['gname'])
            if cur is None or cur['key'] != key:
                cur = dict(key=key, stage=r['sname'], label=r['gname'], games=0, rows=[])
                out.append(cur)
            cur['rows'].append((r['team_id'], r['played'] or 0, r['wins'] or 0, r['losses'] or 0,
                                r['pf'] or 0, r['pa'] or 0, r['diff'] or 0, r['pts'] or 0))
        for tb in out:
            tb['games'] = sum(r[1] for r in tb['rows']) // 2
            if t == 51 and tb['label'] in ('\u0627\u0644\u0645\u062c\u0645\u0648\u0639\u0629 \u0627\u0644\u062b\u0627\u0646\u064a\u0629', '\u0627\u0644\u0645\u062c\u0645\u0648\u0639\u0629 \u0627\u0644\u0631\u0627\u0628\u0639\u0629'):
                tb['official'] = True
            if t == 121 and tb['label'] == 'المجموعة الأولى':
                # owner's official table (poster from the federation, 18-12-2026): top four promoted
                tb['official'] = True
                tb['promotion'] = 4
        return out
    stages = q("""select s.id, s.name_ar, s.ordinal,
                         (select min(m2.match_date) from matches m2 where m2.stage_id=s.id) first_game
                  from stages s where s.tournament_id=?
                  order by coalesce(first_game, '9999'), s.ordinal, s.id""", (t,))
    for st in stages:
        games = q("""select m.id, m.match_date, m.team_a_id, m.team_b_id, m.score_a, m.score_b
                     from matches m where m.stage_id=? and m.status='finished'
                       and m.score_a is not null and m.score_b is not null""", (st['id'],))
        if not games: continue
        rec = {}
        for m in games:
            for me, op, sc, oc in ((m['team_a_id'], m['team_b_id'], m['score_a'], m['score_b']),
                                   (m['team_b_id'], m['team_a_id'], m['score_b'], m['score_a'])):
                d = rec.setdefault(me, dict(p=0, w=0, l=0, pf=0, pa=0))
                d['p'] += 1; d['pf'] += sc; d['pa'] += oc
                if sc > oc: d['w'] += 1
                elif sc < oc: d['l'] += 1
        rows = [(me, d['p'], d['w'], d['l'], d['pf'], d['pa'], d['pf'] - d['pa'], 2 * d['w'] + d['l'])
                for me, d in rec.items()]
        rows.sort(key=lambda r: (-r[7], -r[6], -r[4]))
        out.append(dict(stage=st['name_ar'], label=st['name_ar'], games=len(games), rows=rows))
    return out

def results_for(t, limit=12):
    return q("""select m.id, m.match_date, m.score_a, m.score_b, ta.name_ar an, tb.name_ar bn,
                       ta.id aid, tb.id bid
                from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                where m.tournament_id=? and m.status='finished' and m.score_a is not null
                order by m.match_date desc, m.id desc limit ?""", (t, limit))

def block(tables, results, lang):
    ar = lang == 'ar'
    o = []
    o.append('<h2 style="font-size:20px;color:#1B2A41;margin:18px 0 6px">%s</h2>' % ('ترتيب كل مرحلة' if ar else 'Tables'))
    for tb in tables:
        head = tb['stage'] if tb['label'] == tb['stage'] else '%s — %s' % (tb['stage'], tb['label'])
        o.append('<h3 style="font-size:17px;margin:16px 0 4px">%s</h3>' % E(head))
        if tb.get('official'):
            o.append('<p style="font-size:13px;color:#0B7A3B;font-weight:700;margin:0 0 6px">%s</p>' % (
                'الجدول الرسمي — من جدول المنطقة الرسمي بتاريخ ١٨-١٢-٢٠٢٦.' if ar
                else 'Official table — from the region\'s official table dated 18-12-2026.'))
        else:
            o.append('<p style="font-size:13px;color:#5A6B80;margin:0 0 6px">%s</p>' % (
                'عدد الماتشات المنتهية في الجدول: %d — الترتيب خاص بالمرحلة دي.' % tb['games'] if ar
                else 'Finished matches in this table: %d — the table covers this stage only.' % tb['games']))
        promo = tb.get('promotion')
        o.append('<table style="border-collapse:collapse;width:100%%;margin:6px 0">'
                 '<tr><th>#</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th>%s</tr>'
                 % ((('الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط') if ar
                    else ('Team', 'P', 'W', 'L', 'PF', 'PA', 'Diff', 'Pts'))
                    + (('<th>%s</th>' % ('الصعود' if ar else 'Promoted')) if promo else '',)))
        for i, (me, p, w, l, pf, pa, diff, pts) in enumerate(tb['rows'], 1):
            name, page = team_link(me, name_en=not ar)
            who = '<a href="%s">%s</a>' % (page, name) if page else name
            up = ('<td style="color:#0B7A3B;font-weight:700">↑</td>' if promo and i <= promo else '<td>—</td>') if promo else ''
            o.append('<tr><td>%d</td><td style="text-align:right">%s</td><td>%d</td><td>%d</td><td>%d</td>'
                     '<td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td>%s</tr>' % (i, who, p, w, l, pf, pa, diff, pts, up))
        o.append('</table>')
    if results:
        o.append('<h2 style="font-size:20px;color:#1B2A41;margin:18px 0 6px">%s</h2>' % ('آخر النتايج' if ar else 'Latest results'))
        o.append('<ul style="line-height:1.9">')
        for m in results:
            a, ap = team_link(m['aid'], name_en=not ar); b, bp = team_link(m['bid'], name_en=not ar)
            left = '<a href="%s">%s</a>' % (ap, a) if ap else a
            right = '<a href="%s">%s</a>' % (bp, b) if bp else b
            mp = 'm-%d.html' % m['id']
            link = ('<a href="%s">%s</a>' % (mp, E(m['match_date']))) if os.path.exists(ROOT + '/p/' + mp) else E(m['match_date'])
            o.append('<li>%s · %s <b>%d-%d</b> %s</li>' % (link, left, m['score_a'], m['score_b'], right))
        o.append('</ul>')
    return ''.join(o)

def build(page):
    t = page['tid']
    tables = tables_for(t)
    results = results_for(t)
    if not tables:
        print('SKIP tid %d: no finished matches' % t); return None
    made = []
    for lang in ('ar', 'en'):
        ar = lang == 'ar'
        tpl_path = (ROOT + '/p/standings.html') if ar else (ROOT + '/en/p/en-standings.html')
        out_path = (ROOT + '/p/%s.html' % page['slug']) if ar else (ROOT + '/en/p/%s.html' % page['en'])
        s = io.open(tpl_path, encoding='utf-8').read()
        title = page['ar_title'] if ar else page['en_title']
        desc = page['ar_desc'] if ar else page['en_desc']
        h1 = page['ar_h1'] if ar else page['en_h1']
        intro = page['ar_intro'] if ar else page['en_intro']
        url_ar = '%s/p/%s.html' % (BASE, page['slug'])
        url_en = '%s/en/p/%s.html' % (BASE, page['en'])
        url = url_ar if ar else url_en
        s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1, flags=re.S)
        for pat, val in ((r'(<meta name="description" content=")[^"]*(")', desc),
                         (r'(property="og:title" content=")[^"]*(")', title),
                         (r'(name="twitter:title" content=")[^"]*(")', title),
                         (r'(property="og:description" content=")[^"]*(")', desc),
                         (r'(name="twitter:description" content=")[^"]*(")', desc),
                         (r'(<link rel="canonical" href=")[^"]*(")', url),
                         (r'(<meta property="og:url" content=")[^"]*(")', url)):
            s = re.sub(pat, lambda m: m.group(1) + val + m.group(2), s, count=1)
        s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*"/>',
                   '<link rel="alternate" hreflang="ar" href="%s"/>' % url_ar, s, count=1)
        s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*"/>',
                   '<link rel="alternate" hreflang="en" href="%s"/>' % url_en, s, count=1)
        s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*"/>',
                   '<link rel="alternate" hreflang="x-default" href="%s"/>' % url_ar, s, count=1)
        s = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",
                   lambda m: m.group(1) + '\n' + h1 + '\n' + m.group(2), s, count=1, flags=re.S)
        start = s.index("post-body entry-content float-container")
        start = s.index('>', start) + 1
        end = s.index("<div class='post-bottom'>")
        content = ('<p style="font-size:15px">%s</p>' % intro) + block(tables, results, lang)
        s = s[:start] + content + s[end:]
        io.open(out_path, 'w', encoding='utf-8').write(s)
        made.append(out_path.replace(ROOT + '/', ''))
    print('built', page['slug'], made)
    return made

for p in PAGES:
    if ONLY and p['slug'] != ONLY: continue
    build(p)
