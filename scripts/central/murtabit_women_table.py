#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جداول دوري المرتبط سيدات — الأربعة كل جدول بعنوانه ولينك مجموعته — + قسم «الدور الأول».

Stage 168 mixes the first round (matches with no group) with the second round's four groups.
The page used to show one combined table computed from every match in the stage, which hid the
four groups and counted first-round games into the group ranking. This writes:

  * four tables (المجموعة الأولى/الثانية للمراكز ١-٨، الثالثة/الرابعة للمراكز ٩-١٦), each computed
    only from its own group's finished matches, each with its group page link;
  * one collapsed «الدور الأول» section listing the stage's matches that belong to no group,
    so they are shown instead of hanging with nowhere to appear.

System: win 2, loss 1; order: points, difference, points for. Nothing is invented: a match
without a score is not counted and is not shown with a zero.

Usage: murtabit_women_table.py ROOT [--dry]
"""
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
STAGE = 168
MARK = "<!--MW_TABLE-->"
MARK_R1 = "<!--MW_ROUND1-->"
NOTE = ("الجدول محسوب من نتايج المرحلة — المصدر الرسمي للنتايج: "
        '<a href="https://ebl.web.geniussports.com/competitions/?WHurl=%2Fcompetition%2F50118%2Fschedule" '
        'rel="nofollow noopener" target="_blank">منصة الاتحاد</a>')

WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_date(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s' % (WD[dt.weekday()], dt.day, MON[dt.month - 1])


OFF_SRC = ("جدول الاتحاد المصري لكرة السلة المطبوع (صورة EBF بتاريخ ٣٠ نوفمبر ٢٠٢٦) — تراكمي بعد "
           "الدور الأول والدور الثاني. نتايج الدور الأول لسه بتتجمع عندنا، فالجدول ده هو جدول الاتحاد "
           "مش محسوب من نتايجنا.")


def official_html(off_rows, team_link, heading=True):
    """The federation's printed table (rank + points only — that is all the source gives)."""
    if not off_rows:
        return []
    th = 'style="background:#1B2A41;color:#fff;padding:8px 6px;font-size:13px"'
    td = 'style="padding:7px 6px;border-bottom:1px solid #E5E9F0;font-size:14px"'
    out = []
    if heading:
        out.append('<h4 style="font-size:15px;color:#1B2A41;margin:14px 0 2px">الترتيب الرسمي</h4>')
    out.append('<p style="font-size:13px;color:#5A6A80;margin:0 0 6px">%s</p>' % OFF_SRC)
    out.append('<div style="overflow-x:auto;margin:6px 0 10px">'
               '<table style="width:100%%;border-collapse:collapse;text-align:center">'
               '<thead><tr><th %s>#</th><th %s style="text-align:right">الفريق</th><th %s>النقاط</th>'
               '</tr></thead><tbody>' % (th, th, th))
    for rank, tid, pts in off_rows:
        out.append('<tr><td %s>%d</td><td %s style="text-align:right">%s</td><td %s><b>%d</b></td></tr>'
                   % (td, rank, td, team_link(NAMES.get(tid, '?'), tid), td, pts))
    out.append('</tbody></table></div>')
    return out


def table_html(rows, team_link):
    th = 'style="background:#1B2A41;color:#fff;padding:8px 6px;font-size:13px"'
    td = 'style="padding:7px 6px;border-bottom:1px solid #E5E9F0;font-size:14px"'
    out = ['<div style="overflow-x:auto;margin:6px 0 4px">',
           '<table style="width:100%;border-collapse:collapse;text-align:center">',
           '<thead><tr>',
           '<th %s>#</th><th %s style="text-align:right">الفريق</th>'
           '<th %s>لعب</th><th %s>فوز</th><th %s>خسارة</th><th %s>له</th><th %s>عليه</th>'
           '<th %s>الفارق</th><th %s>النقاط</th>' % (th, th, th, th, th, th, th, th, th),
           '</tr></thead><tbody>']
    for i, (name, tid, p, w, l, pf, pa, pts) in enumerate(rows, 1):
        out.append('<tr><td %s>%d</td><td %s style="text-align:right">%s</td>'
                   '<td %s>%d</td><td %s>%d</td><td %s>%d</td><td %s>%d</td><td %s>%d</td>'
                   '<td %s>%+d</td><td %s><b>%d</b></td></tr>'
                   % (td, i, td, team_link(name, tid), td, p, td, w, td, l, td, pf, td, pa,
                      td, pf - pa, td, pts))
    out.append('</tbody></table></div>')
    return "\n".join(out)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"
    dry = '--dry' in sys.argv
    con = sqlite3.connect(DB)
    cur = con.cursor()
    try:
        DECL = dict(cur.execute("select match_id, winner_team_id from match_declared_win").fetchall())
    except sqlite3.OperationalError:
        DECL = {}
    names = dict(cur.execute("select id, name_ar from teams").fetchall())
    global NAMES
    NAMES = names
    try:
        OFF = {}
        for gid, tid, rank, pts in cur.execute("select group_id,team_id,rank,total_pts from group_points"):
            OFF.setdefault(gid, []).append((rank, tid, pts))
        for g in OFF:
            OFF[g].sort()
    except sqlite3.OperationalError:
        OFF = {}

    def team_link(name, tid):
        if os.path.exists(os.path.join(root, "p", "tm-%d.html" % tid)):
            return '<a href="tm-%d.html">%s</a>' % (tid, name)
        return name

    def stats(where, args):
        st = {}
        for mid, a, b, sa, sb, status in cur.execute(
                "select id, team_a_id, team_b_id, score_a, score_b, status from matches where stage_id=? and " + where,
                (STAGE,) + args):
            for t in (a, b):
                if t:
                    st.setdefault(t, dict(p=0, w=0, l=0, pf=0, pa=0))
            if status != 'finished' or not a or not b:
                continue
            if sa is None or sb is None:
                w = DECL.get(mid)
                if w:
                    st[a]['p'] += 1; st[b]['p'] += 1
                    if w == a: st[a]['w'] += 1; st[b]['l'] += 1
                    else: st[b]['w'] += 1; st[a]['l'] += 1
                continue
            st[a]['p'] += 1; st[b]['p'] += 1
            st[a]['pf'] += sa; st[a]['pa'] += sb
            st[b]['pf'] += sb; st[b]['pa'] += sa
            if sa > sb:
                st[a]['w'] += 1; st[b]['l'] += 1
            else:
                st[b]['w'] += 1; st[a]['l'] += 1
        rows = [(names.get(t, '?'), t, s['p'], s['w'], s['l'], s['pf'], s['pa'], s['w'] * 2 + s['l'])
                for t, s in st.items()]
        rows.sort(key=lambda r: (-r[7], -(r[5] - r[6]), -r[5], r[0]))
        return rows

    groups = cur.execute("select id, name_ar, ordinal from groups where stage_id=? order by ordinal",
                         (STAGE,)).fetchall()
    parts = [MARK, '<h2>جداول المجموعات</h2>',
             '<p style="font-size:14px;color:#5A6A80;margin:0 0 10px">أربع مجموعات: '
             'الأولى والثانية على المراكز ١–٨، والثالثة والرابعة على المراكز ٩–١٦. '
             'كل جدول محسوب من نتايج مجموعته بس.</p>']
    try:
        DW = cur.execute("""select m.id, m.group_id, m.match_date, ta.name_ar, tb.name_ar, tw.name_ar
                              from matches m join match_declared_win w on w.match_id=m.id
                              join teams tw on tw.id=w.winner_team_id
                              left join teams ta on ta.id=m.team_a_id
                              left join teams tb on tb.id=m.team_b_id
                              where m.stage_id=?""", (STAGE,)).fetchall()
    except sqlite3.OperationalError:
        DW = []
    DWNOTE = '<!--DW_NOTE-->'
    def dw_note(gid):
        out = []
        for mid, g, d, a, b, w in DW:
            if g != gid:
                continue
            out.append('<p style="font-size:13px;color:#1B2A41;background:#FFE3CC;border-radius:8px;'
                       'padding:6px 10px;margin:6px 0 0">مباراة %s × %s (%s) فوز لـ<b>%s</b> — '
                       'بدون نتيجة مسجلة.</p>' % (a, b, ar_date(d), w))
        return out
    for gid, gname, gord in groups:
        rows = stats("group_id=?", (gid,))
        title = gname.replace('(', '— (').strip()
        parts.append('<h3 style="font-size:17px;color:#1B2A41;margin:18px 0 4px">%s</h3>' % title)
        parts.append('<p style="margin:0 0 4px"><a href="g-%d.html">صفحة المجموعة ونتايجها</a>'
                     ' · %d فرق</p>' % (gid, len(rows)))
        parts.extend(official_html(OFF.get(gid, []), team_link))
        parts.append('<details class="grp"><summary>تفاصيل من النتائج المسجلة عندنا (الدور الثاني)</summary>'
                     '<div class="gin">')
        parts.append(table_html(rows, team_link))
        parts.extend(dw_note(gid))
        parts.append('</div></details>')
    parts.append('<p style="font-size:13px;color:#5A6A80;margin:10px 0 0">%s</p>' % NOTE)
    parts.append('<!--/MW_TABLE-->')
    block = "\n".join(parts)

    # الدور الأول: the stage's matches that belong to no group
    # a knockout match imported a second time without its stage must not show up as round one
    dupes = {r[0] for r in cur.execute("""select m.id from matches m join matches k
                 on k.tournament_id=m.tournament_id and k.stage_id in (170,172,276,280)
                and k.team_a_id=m.team_a_id and k.team_b_id=m.team_b_id
                and k.score_a is m.score_a and k.score_b is m.score_b
              where m.stage_id=? and m.group_id is null""", (STAGE,))}
    first = [r for r in cur.execute("""select m.match_date, ta.name_ar, m.score_a, m.score_b, tb.name_ar,
                                  coalesce(v.name_ar,''), m.id
                           from matches m left join teams ta on ta.id=m.team_a_id
                           left join teams tb on tb.id=m.team_b_id
                           left join venues v on v.id=m.venue_id
                           where m.stage_id=? and m.group_id is null and m.match_date is not null
                           order by m.match_date, m.id""", (STAGE,)).fetchall() if r[6] not in dupes]
    print("round-1 duplicates dropped:", len(dupes))
    r1 = [MARK_R1, '<h2>الدور الأول</h2>',
          '<p style="font-size:14px;color:#5A6A80;margin:0 0 10px">%d مباراة لُعبت قبل تقسيم المجموعات، '
          'وهي مش جزء من جداول المجموعات فوق.</p>' % len(first),
          '<details class="grp"><summary>نتايج الدور الأول (%d)</summary><div class="gin">'
          '<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px">'
          '<thead><tr><th>التاريخ</th><th>المباراة</th><th>النتيجة</th><th>الملعب</th></tr></thead><tbody>' % len(first)]
    for d, a, sa, sb, b, vn, mid in first:
        res = ('%d–%d' % (sa, sb)) if sa is not None and sb is not None else '—'
        r1.append('<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee"><a href="m-%d.html">%s × %s</a></td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee"><b>%s</b></td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>'
                  % (ar_date(d), mid, a or '—', b or '—', res, vn))
    r1.append('</tbody></table></div></div></details>')
    r1.append('<!--/MW_ROUND1-->')
    block_r1 = "\n".join(r1)

    def inject(path, anchor_re, blocks):
        p = os.path.join(root, path)
        s = open(p, encoding="utf8").read()
        s = re.sub(MARK + ".*?<!--/MW_TABLE-->", "", s, flags=re.S)
        s = re.sub(MARK_R1 + ".*?<!--/MW_ROUND1-->", "", s, flags=re.S)
        m = re.search(anchor_re, s)
        if not m:
            print("%s: anchor not found" % path)
            return
        s = s[:m.start()] + "\n".join(blocks) + "\n" + s[m.start():]
        if not dry:
            open(p, "w", encoding="utf8").write(s)
        print("%s: %s (%d groups, %d first-round matches)"
              % (path, 'dry' if dry else 'written', len(groups), len(first)))

    # the official printed table above each group page's own table
    OFFM, OFFE = '<!--OFF_TBL-->', '<!--/OFF_TBL-->'
    for gid, gname, gord in groups:
        blk = official_html(OFF.get(gid, []), team_link)
        gp = os.path.join(root, "p", "g-%d.html" % gid)
        if not blk or not os.path.exists(gp):
            continue
        gs = open(gp, encoding="utf8").read()
        gs = re.sub(OFFM + ".*?" + OFFE, "", gs, flags=re.S)
        j = gs.find("<table")
        if j < 0:
            continue
        gs = gs[:j] + OFFM + "\n".join(blk) + OFFE + gs[j:]
        if not dry:
            open(gp, "w", encoding="utf8").write(gs)
        print("p/g-%d.html: %s (official table)" % (gid, 'dry' if dry else 'written'))

    # the same note under the group's own page table
    for gid, gname, gord in groups:
        notes = dw_note(gid)
        if not notes:
            continue
        gp = os.path.join(root, "p", "g-%d.html" % gid)
        if not os.path.exists(gp):
            continue
        gs = open(gp, encoding="utf8").read()
        gs = re.sub(DWNOTE + ".*?<!--/DW_NOTE-->", "", gs, flags=re.S)
        if "</table>" in gs:
            j = gs.find("</table>") + len("</table>")
            gs = gs[:j] + "\n" + DWNOTE + "\n".join(notes) + "<!--/DW_NOTE-->" + gs[j:]
            if not dry:
                open(gp, "w", encoding="utf8").write(gs)
            print("p/g-%d.html: %s (declared-win note)" % (gid, 'dry' if dry else 'written'))

    inject("p/standings-murtabit-women.html", r"<div class='post-body[^>]*>", [block])
    inject("p/c-premier-women.html", r'<h2[^>]*>\s*مباريات دوري المرتبط سيدات', [block, block_r1])


if __name__ == "__main__":
    main()
