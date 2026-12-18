# -*- coding: utf-8 -*-
"""Standalone page for one merged tournament (all stages in one page).
Usage: merged_tournament_page.py [ROOT] <tournament_id> [<tournament_id> ...]
Clones the c-u16-girls.html shell, rebuilds the body from the DB, patches SEO.
Team links come from data/search-index.json titles (name - age label); no guess, no link when unsure.
"""
import sqlite3, re, sys, json, html, urllib.parse as up, os
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

from datetime import datetime

ROOT = '/tmp/gm'
args = sys.argv[1:]
if args and args[0].startswith('/'):
    ROOT = args[0].rstrip('/'); args = args[1:]
TIDS = [int(x) for x in args]
R = ROOT + '/'
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db')
SHELL = clean_shell(open(R + 'p/c-u16-girls.html', encoding='utf8').read())

AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

def adate(d):
    if not d: return ''
    try: dt = datetime.strptime(d, '%Y-%m-%d')
    except Exception: return d
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, AR_M[dt.month - 1], dt.year)

# team page slugs from the search index: "اسم - فئة: ..." -> /p/slug.html
IDX = json.load(open(R + 'data/search-index.json', encoding='utf8'))
TEAMMAP = {}
for title, path in IDX:
    if not re.match(r'^/p/t-[a-z0-9-]+\.html$', path or ''): continue
    t = re.sub(r'<[^>]+>', '', title or '')
    if ' - ' not in t: continue
    nm = t.split(' - ', 1)[0].strip()
    TEAMMAP.setdefault(nm, []).append(path.rsplit('/', 1)[-1])

def tlink(tid_name, code):
    for slug in TEAMMAP.get(tid_name, []):
        if ('-' + code + '.html') in slug or ('-' + code + '-') in slug:
            if os.path.exists(R + 'p/' + slug):
                return '<a class="tl" href="%s">%s</a>' % (slug, E(tid_name))
    return E(tid_name)

def plural(n, one, few, many):
    if n == 1: return one
    if 3 <= n <= 10: return few
    return many

def slugify_reg(region):
    return {'الإسكندرية': 'alex', 'القاهرة': 'cairo', 'الجيزة': 'giza', 'الدقهلية': 'dakahlia',
            'الغربية': 'gharbia', 'الشرقية': 'sharqia', 'البحيرة': 'beheira', 'كفر الشيخ': 'kfs',
            'بورسعيد': 'portsaid', 'أسيوط': 'assiut'}.get(region, re.sub(r'\s+', '-', region))


def _strip_legacy(html_src):
    """Remove legacy <details class="grp" id="stNN"> blocks (balanced, they nest)."""
    out = html_src
    while True:
        m = re.search(r'<details[^>]*\bid="st\d+"[^>]*>', out)
        if not m: break
        i = m.start(); depth = 0; j = i
        while True:
            nxt = re.search(r'<details\b|</details>', out[j:])
            if not nxt: j = len(out); break
            tok = nxt.group(0); j += nxt.end()
            if tok.startswith('</'): depth -= 1
            else: depth += 1
            if depth == 0: break
        out = out[:i] + out[j:]
    return out

out = []
for tid in TIDS:
    t = db.execute("""select t.name_ar,a.code,a.name_ar,r.name_ar,t.region_id
                      from tournaments t join age_groups a on a.id=t.age_group_id
                      left join regions r on r.id=t.region_id where t.id=?""", (tid,)).fetchone()
    name, code, agelabel, region, rid = t
    pfx = os.environ.get('MTP_PAGE_PREFIX', 'c-%s-' % slugify_reg(region))
    page = pfx % code if '%s' in pfx else pfx + code + '.html'
    stages = db.execute("""select s.id,s.name_ar,s.ordinal,s.stage_type,
                                  (select count(*) from matches m where m.stage_id=s.id)
                           from stages s where s.tournament_id=? order by s.ordinal""", (tid,)).fetchall()
    stages = [s for s in stages if s[4] > 0]
    _first = {r[0]: r[1] for r in db.execute("select stage_id, min(match_date) from matches where tournament_id=? group by stage_id", (tid,))}
    def _rank(nm):
        if 'التمهيدي' in nm: return 5
        if 'الثاني' in nm and 'قبل' not in nm: return 20
        if 'الثالث' in nm: return 30
        if 'الرابع' in nm: return 40
        if 'قبل النهائي' in nm: return 60
        if 'المجمعة' in nm: return 65
        if 'النهائي' in nm: return 70
        if 'تحديد المراكز' in nm or 'المراكز' in nm: return 90
        if 'الأول' in nm: return 10
        return 50
    stages = sorted(stages, key=lambda x: (_rank(x[1]), _first.get(x[0]) or '9999', x[2]))
    ms = db.execute("""select m.id,m.stage_id,m.match_date,m.match_time,m.score_a,m.score_b,m.status,
                              m.is_walkover,m.team_a_id,m.team_b_id,m.venue_id,m.group_id
                       from matches m where m.tournament_id=?
                       order by coalesce(m.match_date,'9999'),coalesce(m.match_time,'99:99'),m.id""", (tid,)).fetchall()
    nfin = sum(1 for m in ms if m[6] == 'finished')
    teams = {}
    for m in ms:
        for tix in (8, 9):
            if m[tix]: teams[m[tix]] = None
    tn = {}
    for tidx in teams:
        r = db.execute("select name_ar from teams where id=?", (tidx,)).fetchone()
        if r: tn[tidx] = r[0]
    dates = sorted({m[2] for m in ms if m[2]})
    d0, d1 = (dates[0], dates[-1]) if dates else ('', '')
    body = ['<div dir="rtl" style="text-align:right">']
    body.append('<p style="font-size:15px;line-height:1.9" dir="rtl"><b>%s</b> — %d %s في %d %s، من %s إلى %s، بمشاركة %d فريقًا (موسم 2026/2027).%s</p>'
                % (E(name), len(ms), plural(len(ms), 'مباراة', 'مباريات', 'مباراة'), len(stages), plural(len(stages), 'مرحلة', 'مراحل', 'مرحلة'), adate(d0), adate(d1), len(tn),
                   ' الصفحة دي فيها نظام البطولة وكل النتائج وروابط الفرق.' if ms else ''))
    chips = []
    for oid in TIDS:
        o = db.execute("select a.code,r.name_ar,a.name_ar from tournaments t join age_groups a on a.id=t.age_group_id left join regions r on r.id=t.region_id where t.id=?", (oid,)).fetchone()
        if not o: continue
        opage = (os.environ['MTP_PAGE_PREFIX'] % o[0]) if os.environ.get('MTP_PAGE_PREFIX') else 'c-%s-%s.html' % (slugify_reg(o[1]), o[0])
        chips.append('<a class="chip" style="margin:0 5px%s" href="%s">%s</a>' % (';outline:3px solid #1B2A41' if oid == tid else '', opage, E(o[2].replace(' سنة',''))))
    if len(chips) > 1:
        body.append('<p style="line-height:2.2">%s</p>' % ' '.join(chips))
    # stages
    body.append('<h2>نظام البطولة</h2><ol style="line-height:2;font-size:15px">')
    for sid, sname, sord, stype, nm in stages:
        lbl = sname if sname not in ('المباريات القادمة',) else 'المرحلة %d' % sord
        body.append('<li><a class="tl" href="st-%d.html">%s</a> — %d %s</li>' % (sid, E(lbl), nm, plural(nm, 'مباراة', 'مباريات', 'مباراة')))
    body.append('</ol>')
    # standings
    rows = db.execute("""select s.id,s.name_ar,g.id,g.name_ar,st.rank,st.team_id,st.played,st.wins,st.losses,st.pts
                         from standings st join groups g on g.id=st.group_id join stages s on s.id=g.stage_id
                         where s.tournament_id=? order by s.ordinal,g.ordinal,st.rank""", (tid,)).fetchall()
    if rows:
        body.append('<h2>الترتيب</h2>')
        cur = None
        for sid, sname, gid, gname, rank, team_id, pl, w, l, pts in rows:
            key = (sid, gid)
            if key != cur:
                if cur is not None: body.append('</tbody></table></div>')
                lbl = sname if sname not in ('المباريات القادمة',) else 'المرحلة %d' % db.execute('select ordinal from stages where id=?', (sid,)).fetchone()[0]
                body.append('<h3 style="font-size:16px;color:#1B2A41;margin:16px 0 6px">%s — %s</h3>'
                            % (E(lbl), E(gname or 'المجموعة')))
                body.append('<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
                            + ''.join('<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>' % h
                                      for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'نقاط']) + '</tr></thead><tbody>')
                cur = key
            nmt = db.execute('select name_ar from teams where id=?', (team_id,)).fetchone()
            nmt = nmt[0] if nmt else str(team_id)
            body.append('<tr><td style="border:1px solid #bbb;padding:4px">%s</td><td class="n" style="border:1px solid #bbb;padding:4px">%s</td>'
                        '<td style="border:1px solid #bbb;padding:4px">%s</td><td style="border:1px solid #bbb;padding:4px">%s</td>'
                        '<td style="border:1px solid #bbb;padding:4px">%s</td><td style="border:1px solid #bbb;padding:4px"><b>%s</b></td></tr>'
                        % (rank, tlink(nmt, code), pl, w, l, pts))
        if cur is not None: body.append('</tbody></table></div>')
    # teams
    if tn:
        body.append('<h2>الفرق</h2><p style="font-size:15px;line-height:2">%s</p>'
                    % ' · '.join(tlink(tn[k], code) for k in sorted(tn, key=lambda x: tn[x])))
    # matches
    body.append('<h2>المباريات والنتائج</h2>')
    venue = {}
    for sid, sname, sord, stype, nm in stages:
        lbl = sname if sname not in ('المباريات القادمة',) else 'المرحلة %d' % sord
        body.append('<h3 style="font-size:16px;color:#1B2A41;margin:18px 0 6px">%s</h3>' % E(lbl))
        for m in ms:
            if m[1] != sid: continue
            mid, _, d, tm, sa, sb, st, wo, ta, tb, vid, gid = m
            na = tn.get(ta, '—'); nb = tn.get(tb, '—')
            if vid and vid not in venue:
                v = db.execute('select name_ar from venues where id=?', (vid,)).fetchone()
                venue[vid] = v[0] if v else ''
            vn = venue.get(vid, '')
            if st == 'finished' and sa is not None:
                wa = sa > sb; wb = sb > sa
                body.append('<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s%s</a></small>'
                            '<div class="vs"><span class="tb%s">%s<b class="sv">%d</b>%s</span><span class="vsm">–</span>'
                            '<span class="tb%s">%s<b class="sv">%d</b>%s</span></div><small><span class="fin">انتهت</span>%s%s</small></div>'
                            % (mid, mid, E(name), adate(d), (' · ' + E(tm)) if tm else '',
                               ' win' if wa else '', tlink(na, code), sa, '<i class="wchk">✓</i>' if wa else '',
                               ' win' if wb else '', tlink(nb, code), sb, '<i class="wchk">✓</i>' if wb else '',
                               ' · انسحاب' if wo else '', (' | 📍 ' + E(vn)) if vn else ''))
            else:
                body.append('<div class="mc" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s%s</a></small>'
                            '<div class="vs"><span class="tb">%s</span><span class="vsm">–</span><span class="tb">%s</span></div>'
                            '<small>%s%s</small></div>'
                            % (mid, mid, E(name), adate(d), (' · ' + E(tm)) if tm else '',
                               tlink(na, code), tlink(nb, code),
                               'لم تُلعب بعد' if st == 'scheduled' else 'مؤجلة',
                               (' | 📍 ' + E(vn)) if vn else ''))
    body.append('<p class="dt" style="margin:14px 0;font-size:13px;color:#6b7280">آخر تحديث: %s</p>' % adate(datetime.now().strftime('%Y-%m-%d')))
    body.append('</div>')
    newbody = ''.join(body)

    s = re.sub(r'<!--CAIRO-U16G-R2-DEC08-->.*?</div>', '', SHELL, flags=re.S)
    # drop legacy per-stage blocks (they duplicate the matches and carry stale pf/pa/diff)
    s = _strip_legacy(s)
    i0 = s.find('<span id="results"></span>')
    i1 = s.find('<!--SHR-->')
    assert i0 > 0 and i1 > i0, 'shell markers'
    s = s[:i0] + '<span id="results"></span>' + newbody + s[i1:]
    oldtitle = 'نتائج وترتيب بطولة القاهرة ناشئات تحت 16 سنة'
    newtitle = ('نتائج وترتيب %s' if rows else 'نتائج %s') % name
    ttl = '%s 2026/2027 | Egy Basketball' % newtitle
    dsc = '%s 2026/2027 على Egy Basketball: %d مباراة، %d فريقًا، ترتيب كل مجموعة وكل النتائج.' % (name, len(ms), len(tn))
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(ttl), s, count=1, flags=re.S)
    s = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + ' ' + E(newtitle) + ' ' + m.group(2), s, count=1, flags=re.S)
    s = s.replace('https://egybasketball.com/p/c-u16-girls.html', 'https://egybasketball.com/p/' + page)
    s = s.replace('c-u16-girls.html', page)
    s = re.sub(r'("headline":")[^"]*(")', lambda m: m.group(1) + E(newtitle) + m.group(2), s, count=1)
    for pat in [r'(<meta data-seo="1" name="description" content=")[^"]*(")',
                r'(<meta name="twitter:description" content=")[^"]*(")',
                r'(<meta[^>]*property="og:description" content=")[^"]*(")']:
        s = re.sub(pat, lambda m: m.group(1) + E(dsc) + m.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property="og:title" content=")[^"]*(")', lambda m: m.group(1) + E(ttl) + m.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + E(ttl) + m.group(2), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\s*', '', s, count=1)
    s = s.replace(up.quote(oldtitle), up.quote(newtitle))
    tgt = R + 'p/' + page
    if os.path.exists(tgt):
        prev = open(tgt, encoding='utf8').read()
        mprev = re.search(r"<h1 class='post-title entry-title'>(.*?)</h1>", prev, re.S)
        prev_name = re.sub(r'^\s*نتائج وترتيب\s*|^\s*نتائج\s*', '', mprev.group(1)).strip() if mprev else ''
        if mprev and prev_name != name.strip():
            print('SKIP %s: already holds another tournament (%s)' % (page, mprev.group(1).strip()[:40]))
            continue
    page_url = 'https://egybasketball.com/p/' + os.path.basename(tgt)
    if 'rel="canonical"' not in s:
        s = s.replace('</head>', '<link rel="canonical" href="%s">' % page_url + '</head>', 1)
    open(tgt, 'w', encoding='utf8').write(s)
    out.append((page, name, len(ms), len(tn), len(stages), len(rows)))
for o in out:
    print('|'.join(str(x) for x in o))
