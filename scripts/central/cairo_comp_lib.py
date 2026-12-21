# -*- coding: utf-8 -*-
"""Shared helpers: rebuild a stage block inside a Cairo competition page from the DB."""
import sqlite3, re, html, datetime

DB = '/tmp/central/multi_v3.db'
E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
CS = 'border:1px solid #bbb;padding:4px'


def conn():
    return sqlite3.connect(DB)


def time_ar(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    return '%02d:%s %s' % (h % 12 or 12, m, 'م' if h >= 12 else 'ص')


def dlabel(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[dt.weekday()], dt.day, MON[dt.month - 1], dt.year)


def dshort(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %02d/%02d' % (WD[dt.weekday()], dt.day, dt.month)


def block_end(s, start):
    """index just past the matching </details> for the <details at start"""
    i, depth = start, 0
    while True:
        o = s.find('<details', i)
        cl = s.find('</details>', i)
        if cl < 0:
            return -1
        if 0 <= o < cl:
            depth += 1
            i = o + 8
        else:
            depth -= 1
            i = cl + 10
            if depth == 0:
                return i


def page_links(page):
    links = {}
    for href, name in re.findall(r'<a class="tl" href="([^"]+)">([^<]+)</a>', page):
        links.setdefault(html.unescape(name).strip(), href)
    return links


def compute_standings(c, page, sid):
    ms = c.execute("""select ta.name_ar,tb.name_ar,score_a,score_b from matches m
        left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
        where m.stage_id=?""", (sid,)).fetchall()
    agg = {}
    for na, nb, sa, sb in ms:
        if not na or not nb:
            continue
        for nm in (na, nb):
            agg.setdefault(nm, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0})
        if sa is None or sb is None:
            continue
        A, B = agg[na], agg[nb]
        A['p'] += 1; B['p'] += 1
        A['f'] += sa; A['a'] += sb; B['f'] += sb; B['a'] += sa
        if sa > sb:
            A['w'] += 1; B['l'] += 1
        else:
            B['w'] += 1; A['l'] += 1
    if not agg:
        return ''
    rows = sorted(agg.items(), key=lambda kv: (-(kv[1]['w'] * 2 + kv[1]['l']), -(kv[1]['f'] - kv[1]['a'])))
    tlinks = {}
    for href, name in re.findall(r'<a href="(t-[^"]+)">([^<]+)</a>', page):
        tlinks.setdefault(html.unescape(name).strip(), href)
    body = ''
    for i, (nm, s) in enumerate(rows, 1):
        nmh = '<a href="%s">%s</a>' % (tlinks[nm], E(nm)) if nm in tlinks else E(nm)
        body += ('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
                 '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">\u200e%+d\u200e</td>'
                 '<td style="%s"><b>%d</b></td></tr>') % (
            CS, i, CS, nmh, CS, s['p'], CS, s['w'], CS, s['l'], CS, s['f'], CS, s['a'], CS, s['f'] - s['a'], CS, s['w'] * 2 + s['l'])
    hdr = ''.join('<th style="%s;background:#eee">%s</th>' % (CS, h) for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'])
    return ('<details class="grp" open><summary>الترتيب</summary><div class="gin"><div class="tw">'
            '<table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></div></div></details>') % (hdr, body)


_GS_CACHE = {}


def _GROUPED_STAGES():
    """Stage ids whose standings render as one table per group (data/grouped-stages.json)."""
    if 'v' in _GS_CACHE:
        return _GS_CACHE['v']
    v = set()
    try:
        import json
        v = set(json.load(open('/tmp/gm/data/grouped-stages.json', encoding='utf-8')).get('stages', []))
    except Exception:
        v = set()
    _GS_CACHE['v'] = v
    return v


def _tlinks(page):
    d = {}
    for href, name in re.findall(r'<a class="tl" href="([^"]+)">([^<]+)</a>', page):
        d.setdefault(html.unescape(name).strip(), href)
    for href, name in re.findall(r'<a href="(t-[^"]+)">([^<]+)</a>', page):
        d.setdefault(html.unescape(name).strip(), href)
    return d


def group_tables(c, page, sid):
    """One separate standings table per group when the stage has groups in the DB."""
    if sid not in _GROUPED_STAGES():
        return ''
    gs = c.execute('select id,name_ar,ordinal from groups where stage_id=? order by ifnull(ordinal,id)', (sid,)).fetchall()
    if not gs:
        return ''
    tl = _tlinks(page)
    hdr = ''.join('<th style="%s;background:#eee">%s</th>' % (CS, h) for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'])
    out = '<p style="font-weight:800;color:#1B2A41;margin:8px 0 4px">أول وتاني كل مجموعة بيصعدوا للدور قبل النهائي</p>'
    for gid, gname, _o in gs:
        names = [r[0] for r in c.execute('select t.name_ar from group_teams gt join teams t on t.id=gt.team_id where gt.group_id=? order by t.name_ar', (gid,))]
        agg = dict((nm, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0}) for nm in names)
        for na, nb, sa, sb in c.execute("""select ta.name_ar,tb.name_ar,score_a,score_b from matches m
                left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
                where m.stage_id=? and m.group_id=?""", (sid, gid)).fetchall():
            if not na or not nb:
                continue
            agg.setdefault(na, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0})
            agg.setdefault(nb, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0})
            if sa is None or sb is None:
                continue
            A, B = agg[na], agg[nb]
            A['p'] += 1; B['p'] += 1
            A['f'] += sa; A['a'] += sb; B['f'] += sb; B['a'] += sa
            if sa > sb:
                A['w'] += 1; B['l'] += 1
            else:
                B['w'] += 1; A['l'] += 1
        rows = sorted(agg.items(), key=lambda kv: (-(kv[1]['w'] * 2 + kv[1]['l']), -(kv[1]['f'] - kv[1]['a'])))
        body = ''
        for i, (nm, st) in enumerate(rows, 1):
            nmh = '<a href="%s">%s</a>' % (tl[nm], E(nm)) if nm in tl else E(nm)
            body += ('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
                     '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">\u200e%+d\u200e</td>'
                     '<td style="%s"><b>%d</b></td></tr>') % (
                CS, i, CS, nmh, CS, st['p'], CS, st['w'], CS, st['l'], CS, st['f'], CS, st['a'],
                CS, st['f'] - st['a'], CS, st['w'] * 2 + st['l'])
        out += ('<details class="grp" open><summary>%s</summary><div class="gin"><div class="tw">'
                '<table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead>'
                '<tbody>%s</tbody></table></div></div></details>') % (E(gname), hdr, body)
    return out


def build_block(c, page, sid):
    st = c.execute('select s.id,s.name_ar,s.has_standings,t.name_ar from stages s join tournaments t on t.id=s.tournament_id where s.id=?', (sid,)).fetchone()
    if not st:
        return None, 0, 'stage not found'
    _, sname, has_std, tname = st
    ms = c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,ta.name_ar,tb.name_ar,v.name_ar
      from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
      left join venues v on v.id=m.venue_id where m.stage_id=? and m.match_date is not null order by m.match_date,m.match_time,m.id""", (sid,)).fetchall()
    if not ms:
        return None, 0, 'no matches'
    links = page_links(page)
    days = {}
    for r in ms:
        days.setdefault(r[1], []).append(r)
    cards = ''
    for d in sorted(days):
        inner = ''
        for mid, dd, tm, stt, sa, sb, na, nb, vn in days[d]:
            done = sa is not None and sb is not None
            missing = (not done) and stt == 'finished'
            if done:
                sc = '<span class="sc">%d - %d</span>' % (sa, sb)
            elif missing:
                sc = '<span class="sc">\u2014</span>'
            else:
                sc = '<span class="sc">%s</span>' % time_ar(tm)
            if done:
                stat = '<span class="fin">انتهت</span>'
            elif missing:
                stat = ''
            elif stt == 'postponed':
                stat = '<span class="pst">مؤجلة</span>'
            else:
                stat = ''  # owner rule: the word «قادمة» never appears on a match card
            inner += ('<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                      '<div class="vs"><span class="tl">%s</span> %s <span class="tl">%s</span></div>'
                      '<small>%s</small></div>') % (
                mid, mid, E(tname), E(dlabel(dd)),
                ('<a class="tl" href="%s">%s</a>' % (links[na], E(na))) if na in links else E(na or ''),
                sc,
                ('<a class="tl" href="%s">%s</a>' % (links[nb], E(nb))) if nb in links else E(nb or ''),
                ' | '.join([x for x in (stat, time_ar(tm), ('📍 '+E(vn)) if vn else '') if x]))
        cards += '<details class="grp dt"><summary>%s (%d)</summary><div class="gin"><div class="mcl">%s</div></div></details>' % (E(dshort(d)), len(days[d]), inner)
    matches_block = '<details class="grp"><summary>المباريات (%d)</summary><div class="gin">%s</div></details>' % (len(ms), cards)
    # keep an existing standings sub-block verbatim; only compute one for a brand-new block
    std_block = ''
    marker = 'id="st%d"' % sid
    if marker in page:
        s0 = page.rfind('<details', 0, page.find(marker))
        e0 = block_end(page, s0)
        old = page[s0:e0]
        k = old.find('<summary>الترتيب</summary>')
        if k >= 0:
            ds = old.rfind('<details', 0, k)
            std_block = old[ds:block_end(old, ds)]
    if not std_block and has_std:
        std_block = compute_standings(c, page, sid)
    gt = group_tables(c, page, sid)
    if gt:
        std_block = gt
    block = ('<details class="grp stg" id="st%d" open><summary><a class="shl" href="#st%d">%s (%d)</a></summary>'
             '<div class="gin">%s%s</div></details>') % (sid, sid, E(sname), len(ms), std_block, matches_block)
    return block, len(ms), 'ok'


def apply_block(page, sid, block):
    marker = 'id="st%d"' % sid
    if marker in page:
        s0 = page.rfind('<details', 0, page.find(marker))
        e0 = block_end(page, s0)
        return page[:s0] + block + page[e0:], 'replaced'
    lasts = [m.start() for m in re.finditer(r'<details class="grp stg"', page)]
    if lasts:
        e0 = block_end(page, lasts[-1])
        return page[:e0] + block + page[e0:], 'appended'
    # Accordion pages (tournament_accordion.py): sections are <details class="pv-stg"> holding flat match
    # cards, so a new stage is appended in that shape — a nested <details> would break the accordion's own
    # block parser. Owner rule 22 Dec 2026: a stage with matches always has a section on its page.
    pv = [m.start() for m in re.finditer(r'<details class="pv-stg"', page)]
    if pv:
        sec = accordion_section(block)
        if sec:
            e0 = block_end(page, pv[-1])
            return page[:e0] + sec + page[e0:], 'appended-accordion'
    return page, 'no stage container'


def accordion_section(block):
    """Turn a built <details class="grp stg"> block into a flat <details class="pv-stg"> section."""
    m = re.search(r'id="st(\d+)"', block)
    nm = re.search(r'<a class="shl" href="#st\d+">(.*?)\((\d+)\)</a>', block, re.S)
    if not m or not nm:
        return None
    sid, name, n = m.group(1), nm.group(1).strip(), nm.group(2)
    cards = []
    i = 0
    while True:
        k = block.find('<div class="mc ', i)
        if k < 0:
            break
        depth, j = 0, k
        while j < len(block):
            if block.startswith('<div', j):
                depth += 1
                j = block.find('>', j) + 1
                continue
            if block.startswith('</div>', j):
                depth -= 1
                j += 6
                if depth == 0:
                    break
                continue
            j += 1
        cards.append(block[k:j])
        i = j
    if not cards:
        return None
    return ('<details class="pv-stg" id="st%s"><summary><span>%s</span><small>%s مباراة</small></summary>'
            '<div class="pv-ms">%s</div></details>') % (sid, name, n, ''.join(cards))
