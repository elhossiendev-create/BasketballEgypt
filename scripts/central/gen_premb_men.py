# -*- coding: utf-8 -*-
"""Regenerate the Premier B men blocks (AR+EN standings and results) FROM THE CENTRAL DB.
usage: gen_premb_men.py DBPATH ROOT
Only the <details class="grp" id="d-premier-b"> blocks are replaced."""
import sys, re, sqlite3, html, datetime as dt
DB, ROOT = sys.argv[1], sys.argv[2].rstrip('/')
db = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
E = lambda s: html.escape(s, quote=False)
S3 = 'style="border:1px solid #bbb;padding:3px"'
S4 = 'style="border:1px solid #bbb;padding:4px"'
TID = db.execute("select id from tournaments where name_ar='دوري الممتاز ب رجال'").fetchone()[0]
S2 = db.execute("select id from stages where tournament_id=? and ordinal=2", (TID,)).fetchone()[0]
ARW = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}
ARM = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس',
       9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
ENW = {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
ENM = {1: 'January', 2: 'February', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'August',
       9: 'September', 10: 'October', 11: 'November', 12: 'December'}
def rd(f): return open(ROOT + '/' + f, encoding='utf-8').read()
def wr(f, s): open(ROOT + '/' + f, 'w', encoding='utf-8').write(s)
def blk(x, i): return re.search(r'<details class="grp" id="%s">.*?</details>' % i, x, re.S)
def tlink(tid, lang):
    r = db.execute("select name, page_slug from team_page_link where team_id=? and lang=? order by ctx='main' desc", (tid, lang)).fetchone()
    return r

def standings():
    """{group_ordinal: (as_of, rows[(rank,tid,p,w,l,pf,pa,diff,pts)])}"""
    out = {}
    for gid, gname, gord in db.execute("select g.id,g.name_ar,g.ordinal from groups g where g.stage_id=? order by g.ordinal", (S2,)).fetchall():
        base = {}
        for rk, nm, p, w, l, pf, pa, d, pt, note in db.execute(
                "select rank,team_name,played,wins,losses,pf,pa,diff,pts,note from imported_standings where tournament_id=? and group_label=? order by rank",
                (TID, gname)):
            tid = db.execute("select t.id from teams t join group_teams gt on gt.team_id=t.id where gt.group_id=? and t.name_ar=?", (gid, nm)).fetchone()[0]
            base[tid] = [rk, tid, p, w, l, pf, pa, d, pt]
        ms = db.execute("select team_a_id,team_b_id,score_a,score_b from matches where group_id=? and stage_id=? and status='finished'",
                        (gid, S2)).fetchall()
        for a, b, sa, sb in ms:
            for t, f, c in ((a, sa, sb), (b, sb, sa)):
                r = base[t]
                r[2] += 1; r[3] += 1 if f > c else 0; r[4] += 1 if f < c else 0
                r[5] += f; r[6] += c; r[7] = r[5] - r[6]; r[8] += 2 if f > c else 1
        rows = list(base.values())
        rows.sort(key=lambda r: (-r[8], -r[7], -r[5]))
        for i, r in enumerate(rows, 1):
            r[0] = i
        asof = db.execute("select max(match_date) from matches where stage_id=? and status='finished'", (S2,)).fetchone()[0]
        out[gord] = (asof, [tuple(r) for r in rows])
    return out

def dmy(iso):
    d = dt.date.fromisoformat(iso)
    return '%02d-%02d-%d' % (d.day, d.month, d.year)

def rows_html(rows, lang):
    o = ''
    for r in rows:
        n, sl = tlink(r[1], lang)
        o += '<tr><td %s>%d</td><td %s><a class="tl" href="%s">%s</a></td>%s</tr>' % (
            S3, r[0], S3, sl, E(n), ''.join('<td %s>%s</td>' % (S3, v) for v in r[2:]))
    return o

def standings_pages():
    st = standings()
    rounds = db.execute("select count(distinct round_no) from matches where stage_id=?", (S2,)).fetchone()[0]
    # AR
    f = 'p/standings.html'; x = rd(f); b = blk(x, 'd-premier-b').group(0)
    tbs = list(re.finditer(r'<tbody>.*?</tbody>', b, re.S)); assert len(tbs) == 2
    nb = b
    for go in (2, 1):
        t = tbs[go - 1]
        nb = nb[:t.start()] + '<tbody>' + rows_html(st[go][1], 'ar') + '</tbody>' + nb[t.end():]
    nb = re.sub(r'الأرقام حتى [\d-]+ \([^)]*\)\.', 'الأرقام حتى %s (بعد الجولة %s إياب).' % (dmy(st[1][0]), 'الثانية' if rounds == 2 else 'الأولى'), nb)
    wr(f, x[:blk(x, 'd-premier-b').start()] + nb + x[blk(x, 'd-premier-b').end():])
    # EN
    f = 'en/p/en-standings.html'; x = rd(f); b = blk(x, 'd-premier-b').group(0)
    tbs = list(re.finditer(r'<tbody>.*?</tbody>', b, re.S)); assert len(tbs) == 2
    nb = b
    for go in (2, 1):
        t = tbs[go - 1]
        nb = nb[:t.start()] + '<tbody>' + rows_html(st[go][1], 'en') + '</tbody>' + nb[t.end():]
    nb = re.sub(r'Figures up to [\d-]+ \([^)]*\)\.', 'Figures up to %s (after round %d, return leg).' % (dmy(st[1][0]), rounds), nb)
    wr(f, x[:blk(x, 'd-premier-b').start()] + nb + x[blk(x, 'd-premier-b').end():])

def results_pages():
    days = {}
    for mid, d, a, b_, sa, sb, stt, notes, rnd in db.execute(
            "select id,match_date,team_a_id,team_b_id,score_a,score_b,status,notes,round_no from matches where stage_id=? order by match_date, id", (S2,)).fetchall():
        days.setdefault(d, []).append((mid, a, b_, sa, sb, stt, notes))
    # AR
    f = 'p/results.html'; x = rd(f); b = blk(x, 'd-premier-b').group(0)
    head = b[:b.index('<div class="gin">') + len('<div class="gin">')]
    thead = re.search(r'<thead>.*?</thead>', b, re.S).group(0)
    tail = '<p>الترتيب الحالي للمجموعتين في <a href="standings.html#d-premier-b">صفحة الترتيب</a>.</p>'
    body = ''
    for d in sorted(days, reverse=True):
        dd = dt.date.fromisoformat(d)
        rows = days[d]
        rndtxt = rows[0][6]
        h = '<h3>%s %d %s %d | الممتاز ب رجال | %s</h3>' % (ARW[dd.weekday()], dd.day, ARM[dd.month], dd.year, rndtxt)
        tr = ''
        for mid, a, b_, sa, sb, stt, notes in rows:
            gord = db.execute("select g.ordinal from groups g join matches m on m.group_id=g.id where m.id=?", (mid,)).fetchone()[0]
            grp = 'الأولى' if gord == 1 else 'الثانية'
            mno = db.execute("select match_no from matches where id=?", (mid,)).fetchone()[0]
            na, sla = tlink(a, 'ar'); nb2, slb = tlink(b_, 'ar')
            if stt == 'finished':
                sc = '<span dir="rtl" style="unicode-bidi:isolate">%d - %d</span>' % (sa, sb)
            else:
                sc = '-'
            tr += '<tr><td %s>%s</td><td %s>%s</td><td %s><a class="tl" href="%s">%s</a></td><td %s>%s</td><td %s><a class="tl" href="%s">%s</a></td></tr>' % (
                S4, mno, S4, grp, S4, sla, E(na), S4, sc, S4, slb, E(nb2))
        note = ''
        if any(r[5] != 'finished' for r in rows):
            note = '<p style="font-size:13px;color:#555">مباراة الطيران والكهرباء بدون نتيجة معلنة في الجدول المنشور.</p>'
        body += h + '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">' + thead + '<tbody>' + tr + '</tbody></table></div>' + note
    nb = head + body + tail + '</div></details>'
    wr(f, x[:blk(x, 'd-premier-b').start()] + nb + x[blk(x, 'd-premier-b').end():])
    # EN
    f = 'en/p/en-results.html'; x = rd(f); b = blk(x, 'd-premier-b').group(0)
    head = b[:b.index('<div class="gin">') + len('<div class="gin">')]
    thead = re.search(r'<thead>.*?</thead>', b, re.S).group(0)
    tail = '<p>Current group tables are on the <a href="en-standings.html#d-premier-b">Standings page</a>.</p>'
    body = ''
    for d in sorted(days, reverse=True):
        dd = dt.date.fromisoformat(d)
        rows = days[d]
        h = '<h3>%s %d %s %d | Premier B men | Second preliminary stage - round %s, return leg</h3>' % (
            ENW[dd.weekday()], dd.day, ENM[dd.month], dd.year, '2' if '2' in rows[0][6] else '1')
        tr = ''
        for mid, a, b_, sa, sb, stt, notes in rows:
            gord = db.execute("select g.ordinal from groups g join matches m on m.group_id=g.id where m.id=?", (mid,)).fetchone()[0]
            grp = 'Group 1' if gord == 1 else 'Group 2'
            mno = db.execute("select match_no from matches where id=?", (mid,)).fetchone()[0]
            na, sla = tlink(a, 'en'); nb2, slb = tlink(b_, 'en')
            sc = '<span dir="ltr" style="unicode-bidi:isolate">%d - %d</span>' % (sa, sb) if stt == 'finished' else '-'
            tr += '<tr><td %s>%s</td><td %s>%s</td><td %s><a class="tl" href="%s">%s</a></td><td %s>%s</td><td %s><a class="tl" href="%s">%s</a></td></tr>' % (
                S4, mno, S4, grp, S4, sla, E(na), S4, sc, S4, slb, E(nb2))
        note = ''
        if any(r[5] != 'finished' for r in rows):
            note = '<p style="font-size:13px;color:#555">The El Tayaran and El Kahraba match has no published score.</p>'
        body += h + '<div class="tw"><table dir="ltr" style="width:100%;border-collapse:collapse;font-size:14px">' + thead + '<tbody>' + tr + '</tbody></table></div>' + note
    nb = head + body + tail + '</div></details>'
    wr(f, x[:blk(x, 'd-premier-b').start()] + nb + x[blk(x, 'd-premier-b').end():])

standings_pages()
results_pages()
print('premb men blocks regenerated from DB')
for go, (asof, rows) in sorted(standings().items()):
    print('group', go, asof, [(r[1], r[8]) for r in rows])
