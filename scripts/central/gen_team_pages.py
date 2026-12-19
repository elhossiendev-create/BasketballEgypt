# -*- coding: utf-8 -*-
"""Team pages (p/t-team-<id>.html) for every team that has none yet, whatever its region.
Same template as gen_region_teams.py; content only from the DB. Idempotent.
Usage: gen_team_pages.py ROOT"""
import sqlite3
import sys
import os
import html
import re
import importlib.util

def ld(n):
    s = importlib.util.spec_from_file_location(n, '/tmp/central/%s.py' % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

_args = [a for a in sys.argv[1:] if not a.isdigit()]   # daily.sh passes a region id; ROOT is a path
ROOT = (_args[0] if _args else '/tmp/gm').rstrip('/')
if not os.path.isdir(ROOT):
    ROOT = '/tmp/gm'
E = html.escape
MC = ld('match_card')
CL = ld('comp_link')
MC.load_coaches()
MC.load_stages()
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
shell = open(ROOT + '/p/coach-ali-samir.html', encoding='utf8').read()
i = shell.find("<div class='post-body")
j = shell.find("<div class='post-bottom'")
OLDT = 'كابتن علي سمير علي مرسي: مدرب كرة سلة'
TH = 'border:1px solid #bbb;padding:4px;background:#eee'
TD = 'border:1px solid #bbb;padding:4px'
RN = {r[0]: r[1] for r in c.execute('select id,name_ar from regions')}

have = {f for f in os.listdir(ROOT + '/p') if f.startswith(('t-team-', 't-tm-'))}
linked = set()
for r in c.execute("select team_id,page_slug from team_page_link where lang='ar'"):
    if r[1] and os.path.exists(ROOT + '/p/' + r[1]):
        linked.add(r[0])
teams = c.execute("""select t.id,t.name_ar,t.squad_label,cl.id cid,cl.name_ar cname,cl.region_id
                     from teams t join clubs cl on cl.id=t.club_id order by cl.region_id,t.name_ar""").fetchall()
todo = [t for t in teams if t['id'] not in linked and ('t-team-%d.html' % t['id']) not in have
        and ('t-tm-%05d.html' % t['id']) not in have]
print('teams without a page:', len(todo))

slugs = {t['id']: 't-team-%d.html' % t['id'] for t in todo}
for t in todo:
    c.execute("insert or replace into team_page_link(team_id,lang,ctx,name,page_slug) values(?,?,?,?,?)",
              (t['id'], 'ar', 'main', t['name_ar'], slugs[t['id']]))
c.commit()
CL._C.clear()

def comp_fn(tid_):
    return CL.get(ROOT, tid_)

built = 0
for t in todo:
    tid, nm = t['id'], t['name_ar']
    reg = RN.get(t['region_id'], '') if t['region_id'] else ''
    body = ['<div class="nw"><p>%s%s. كل النتائج والمباريات والترتيب من قاعدة بيانات الموقع.</p>'
            % (E(nm), (' — ' + E(reg)) if reg else '')]
    ents = c.execute("""select tr.id,tr.name_ar,a.results_allowed from tournament_teams tt
                        join tournaments tr on tr.id=tt.tournament_id join age_groups a on a.id=tr.age_group_id
                        where tt.team_id=? and tr.status='active' order by tr.id""", (tid,)).fetchall()
    for trid, trn, ra in ents:
        cf = comp_fn(trid)
        body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">%s</h3>'
                    % ('<a class="tl" href="%s">%s</a>' % (cf, E(trn)) if cf else E(trn)))
        st = c.execute("""select g.name_ar,s.rank,s.played,s.wins,s.losses,s.pts from standings s
                          join groups g on g.id=s.group_id join stages sg on sg.id=g.stage_id
                          where sg.tournament_id=? and s.team_id=?""", (trid, tid)).fetchall() if ra else []
        imp = c.execute("select rank,played,wins,losses,pts from imported_standings where tournament_id=? and team_name=?",
                        (trid, nm)).fetchall()
        if st or imp:
            body.append('<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>'
                        + ''.join('<th style="%s">%s</th>' % (TH, h) for h in ('المجموعة', 'المركز', 'لعب', 'فوز', 'خسارة', 'النقاط'))
                        + '</tr></thead><tbody>')
            for g, rk, p, w, l, pts in st:
                body.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, E(str(v))) for v in (g, rk, p, w, l, pts)) + '</tr>')
            for rk, p, w, l, pts in imp:
                body.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, E(str(v))) for v in ('-', rk, p, w, l, pts)) + '</tr>')
            body.append('</tbody></table></div>')
        ms = c.execute("""select m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,
                                 coalesce(ta.name_ar,m.slot_a),coalesce(tb.name_ar,m.slot_b),ta.id,tb.id,
                                 v.name_ar,m.venue_id,v.map_url,m.id,m.stage_id
                          from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
                          left join venues v on v.id=m.venue_id
                          where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?)
                          order by m.match_date is null,m.match_date,m.match_time,m.id""", (trid, tid, tid)).fetchall()
        for d, tm, stt, wo, sa, sb, na, nb, ia, ib, vn, vid, vmu, mid, sid in ms:
            if not ra and stt == 'finished':
                continue
            mh = 'm-%d.html' % mid if os.path.exists(ROOT + '/p/m-%d.html' % mid) else None
            body.append(MC.card(MC.label_for(trid, sid), d, tm, na, slugs.get(ia), nb, slugs.get(ib),
                                vn or None, vmu or None, stt == 'postponed', pref='', href=mh,
                                score=(sa, sb, bool(wo)) if (stt == 'finished' and ra) else None,
                                mid=mid if mh else None, tids=(ia, ib)))
    body.append('</div>')
    h = shell[:i].replace('og-coach-ali-samir.jpg', 'og-default-ar.jpg').replace(OLDT, E(nm))
    h = re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)", lambda m: m.group(1) + E(nm) + m.group(3), h, flags=re.S)
    h = re.sub(r'(<title>)[^<]*(</title>)',
               lambda m: m.group(1) + E(nm) + ': نتائج ومباريات وترتيب كرة السلة | Egy Basketball' + m.group(2), h)
    h = re.sub(r'(name="description" content=")[^"]*',
               lambda m: m.group(1) + E('نتائج ومباريات وترتيب %s%s على Egy Basketball.' % (nm, (' (' + reg + ')') if reg else '')), h)
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', h)
    h = h.replace('coach-ali-samir.html', slugs[tid])
    open(ROOT + '/p/' + slugs[tid], 'w', encoding='utf8').write(
        h + "<div class='post-body entry-content float-container'>" + MC.CSS + ''.join(body) + "</div>" + shell[j:])
    built += 1
print('team pages built', built)
