# -*- coding: utf-8 -*-
"""Insert a complete WBLA 2026 match list (every game, every stage, with result and venue)
into the AR / EN / FR tournament pages, generated from the central DB.

Idempotent: the block lives between <!--WBLAFULL--> and <!--/WBLAFULL--> and is rebuilt each run.
Usage: wbla_full_results.py [ROOT]
"""
import html, io, os, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = html.escape
TID = 115

L = {
 'ar': dict(h2='كل ماتشات البطولة ونتايجها', th=['التاريخ','الوقت','الماتش','النتيجة','الصالة'],
            done='انتهت', grp='دور المجموعات', ko='الأدوار الإقصائية', link='صفحة الماتش',
            pages=['p/wbla-2026.html']),
 'en': dict(h2='All tournament games and results', th=['Date','Time','Game','Score','Venue'],
            done='Final', grp='Group phase', ko='Knockout rounds', link='Match page',
            pages=['en/p/wbla-2026.html']),
 'fr': dict(h2='Tous les matchs et résultats du tournoi', th=['Date','Heure','Match','Score','Salle'],
            done='Terminé', grp='Phase de groupes', ko='Phases finales', link='Feuille de match',
            pages=['fr/p/wbla-2026.html']),
}
MO = {'ar': ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'],
      'en': ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],
      'fr': ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.']}

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
TEAM = {r['id']: r['name_ar'] for r in c.execute('select id,name_ar from teams')}
VEN = {r['id']: r['name_ar'] for r in c.execute('select id,name_ar from venues')}


def nm(tid, lang):
    n = TEAM.get(tid) or ''
    if lang != 'ar':
        # strip the Arabic gloss in "English (عربي)"
        if '(' in n and n.rstrip().endswith(')'):
            n = n.split('(')[0].strip()
    return n


def date_lbl(d, lang):
    y, m, dd = d.split('-')
    return '%s %s' % (int(dd), MO[lang][int(m) - 1])


def time_lbl(t):
    if not t:
        return ''
    h, mi = t.split(':')[:2]
    return '%d:%s' % (int(h), mi)


def rows_for(lang, where, params):
    out = []
    for r in c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,m.venue_id,m.team_a_id,m.team_b_id
        from matches m where m.tournament_id=? and m.status!='cancelled' and %s
        order by m.match_date, coalesce(m.match_time,'99:99'), m.id""" % where, [TID] + params):
        a, b = nm(r['team_a_id'], lang), nm(r['team_b_id'], lang)
        if r['status'] == 'finished' and r['score_a'] is not None:
            mid_cell = '%s <b>%d – %d</b> %s' % (E(a), r['score_a'], r['score_b'], E(b))
            score = '<b>%d – %d</b>' % (r['score_a'], r['score_b'])
        else:
            mid_cell = '%s × %s' % (E(a), E(b))
            score = ''
        out.append('<tr><td>%s</td><td>%s</td><td><a href="m-%d.html">%s</a></td><td>%s</td><td>%s</td></tr>'
                   % (date_lbl(r['match_date'], lang), time_lbl(r['match_time']), r['id'], mid_cell,
                      score, E(VEN.get(r['venue_id'], '') or '')))
    return out


def block(lang):
    d = L[lang]
    css = ('<style>.wfull{width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 18px}'
           '.wfull th,.wfull td{border:1px solid #e3e6ea;padding:6px 8px;text-align:right}'
           '.wfull th{background:#1B2A41;color:#fff;font-weight:700}'
           '.wfull tr:nth-child(even) td{background:#fafbfc}</style>')
    h = ['<!--WBLAFULL-->', css, '<h2 style="font-size:20px;color:#1B2A41;margin:22px 0 8px">%s</h2>' % d['h2']]
    head = ''.join('<th>%s</th>' % x for x in d['th'])
    for gid, gname in c.execute("""select g.id,g.name_ar from groups g join stages st on st.id=g.stage_id
                                   where st.tournament_id=? and st.id=239 order by g.ordinal""", (TID,)).fetchall():
        rows = rows_for(lang, 'm.stage_id=239 and m.group_id=?', [gid])
        if not rows:
            continue
        h.append('<h3 style="font-size:16px;color:#E8590C;margin:16px 0 4px">%s — %s</h3>' % (d['grp'], E(gname)))
        h.append('<table class="wfull"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (head, ''.join(rows)))
    ko = rows_for(lang, 'm.stage_id=277', [])
    if ko:
        h.append('<h3 style="font-size:16px;color:#E8590C;margin:16px 0 4px">%s</h3>' % d['ko'])
        h.append('<table class="wfull"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (head, ''.join(ko)))
    h.append('<!--/WBLAFULL-->')
    return '\n'.join(h)


for lang, d in L.items():
    for page in d['pages']:
        fp = os.path.join(ROOT, page)
        if not os.path.exists(fp):
            print('missing', page); continue
        s = io.open(fp, encoding='utf8').read()
        new = block(lang)
        if '<!--WBLAFULL-->' in s:
            s = s[:s.index('<!--WBLAFULL-->')] + new + s[s.index('<!--/WBLAFULL-->') + len('<!--/WBLAFULL-->'):]
        elif '<footer' in s:
            i = s.index('<footer')
            s = s[:i] + new + s[i:]
        else:
            print('no insert point in', page); continue
        io.open(fp, 'w', encoding='utf8').write(s)
        print('%s: %d rows' % (page, new.count('<tr><td>')))
