# -*- coding: utf-8 -*-
"""Unified team roster block, generated from the DB and injected into the existing team page.

Rules baked in (owner, 2026-12-19):
 - under-18 teams: birth year only, no photos, no contact data, no day/month of birth;
 - men/women: photo/height/nationality only when the source published them;
 - missing data is simply absent (no «غير متاح» wording);
 - a page is generated only for a team that actually has a roster;
 - one roster row per (player, team, tournament): a move makes a new season row, never an edit;
 - a roster row the owner corrected into another spelling of the same shirt number is kept in the DB with
   status='duplicate' and never published (the record is not deleted).

Usage: team_roster_page.py ROOT tournament_id [team_id ...]
"""
import html, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TID = int(sys.argv[2]) if len(sys.argv) > 2 else 4
ONLY = [int(x) for x in sys.argv[3:] if x.isdigit()]
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
ar = lambda v: str(v).translate(AR)

POS_AR = {
    'PG': 'صانع ألعاب', 'SG': 'جناح', 'SF': 'جناح قوي', 'PF': 'ارتكاز', 'C': 'مركز',
    'point guard': 'صانع ألعاب', 'shooting guard': 'جناح', 'small forward': 'جناح قوي',
    'power forward': 'ارتكاز', 'center': 'مركز',
}

START = '<!--ROSTER-->'
END = '<!--/ROSTER-->'


def pos_ar(p):
    p = (p or '').strip()
    if not p:
        return ''
    return POS_AR.get(p, POS_AR.get(p.lower(), p))


def team_rows(tid):
    return c.execute('''select t.id, t.name_ar, t.squad_label, t.slug, cl.name_ar club
                        from teams t left join clubs cl on cl.id=t.club_id where t.id=?''', (tid,)).fetchone()


def meta(tid):
    t = c.execute('select name_ar, season_id, region_id, age_group_id from tournaments where id=?', (tid,)).fetchone()
    season = c.execute('select label from seasons where id=?', (t['season_id'],)).fetchone() if t else None
    region = c.execute('select name_ar from regions where id=?', (t['region_id'],)).fetchone() if t else None
    age = c.execute('select name_ar from age_groups where id=?', (t['age_group_id'],)).fetchone() if t else None
    return dict(name=(t['name_ar'] if t else ''), season=(season['label'] if season else ''),
                region=(region['name_ar'] if region else ''), age=(age['name_ar'] if age else ''))


def category_line(m):
    a = (m['age'] or '').replace('سنة', '').strip()
    gender = 'بنات' if 'ناشئات' in a or 'سيدات' in a else 'بنين'
    num = re.search(r'\d+', a)
    label = ('تحت ' + ar(num.group(0)) + ' – ' + gender) if num else (a + ' – ' + gender)
    return label


def staff(team_id):
    out = []
    for r in c.execute('''select ca.role, co.name from coach_assignments ca join coaches co on co.id=ca.coach_id
                          where ca.team_id=? and (ca.is_current=1 or ca.is_current is null)
                          order by case ca.role when 'مدرب رئيسي' then 0 when 'مدرب مساعد' then 1 else 2 end''',
                       (team_id,)):
        out.append((r['role'], r['name']))
    return out


def roster_rows(team_id):
    return c.execute('''select r.jersey_number, r.position, r.is_captain, r.status, p.full_name_ar, p.birth_year
                        from rosters r join players p on p.id=r.player_id
                        where r.team_id=? and r.tournament_id=? and coalesce(r.status,'')!='duplicate'
                        order by case when r.jersey_number is null then 999 else r.jersey_number end, p.full_name_ar''',
                     (team_id, TID)).fetchall()


def block(team_id):
    t = team_rows(team_id)
    if not t:
        return ''
    rows = roster_rows(team_id)
    if not rows:
        return ''
    m = meta(TID)
    club = (t['club'] or t['name_ar'] or '').strip()
    squad = (t['squad_label'] or '').strip()
    title = club + (' ' + squad if squad else '')
    has_pos = any((r['position'] or '').strip() for r in rows)
    has_year = any(r['birth_year'] for r in rows)
    head = '<th>#</th><th>الاسم</th>'
    if has_pos:
        head += '<th>المركز</th>'
    if has_year:
        head += '<th>سنة الميلاد</th>'
    head += '<th>ملاحظات</th>'
    body = []
    for r in rows:
        notes = []
        if r['is_captain']:
            notes.append('كابتن')
        st = (r['status'] or '').strip()
        if st:
            notes.append(st)
        jn = r['jersey_number']
        jtxt = '' if jn is None else ('٠٠' if jn == 0 else ar(jn))
        cells = '<td>%s</td><td class="n">%s</td>' % (jtxt, E(r['full_name_ar']))
        if has_pos:
            cells += '<td>%s</td>' % E(pos_ar(r['position']))
        if has_year:
            cells += '<td>%s</td>' % (ar(r['birth_year']) if r['birth_year'] else '')
        cells += '<td>%s</td>' % E(' · '.join(notes))
        body.append('<tr>%s</tr>' % cells)
    staff_rows = staff(team_id)
    staff_html = ''
    if staff_rows:
        staff_html = ('<h3 style="font-size:16px;color:#1B2A41;margin:18px 0 6px">الجهاز الفني والإداري</h3>'
                      '<div class="tw3"><table class="tg"><thead><tr><th>الدور</th><th>الاسم</th></tr></thead><tbody>%s</tbody></table></div>'
                      % ''.join('<tr><td>%s</td><td class="n">%s</td></tr>' % (E(role), E(name)) for role, name in staff_rows))
    css = ('<style>.trp{max-width:900px;margin:0 auto}.trp .th{background:#1B2A41;color:#fff;border-radius:14px;padding:14px}'
           '.trp .th h2{color:#fff;margin:0 0 6px;font-size:20px}.trp .th .s{opacity:.9;font-size:14px;line-height:1.8}'
           '.trp h3{font-size:16px;color:#1B2A41;margin:18px 0 6px}'
           '.trp .tw3{overflow-x:auto;margin:6px 0 12px}.trp table.tg{width:100%;border-collapse:collapse;font-size:13px;min-width:0}'
           '.trp table.tg th,.trp table.tg td{border:1px solid #ddd;padding:6px;text-align:center}'
           '.trp table.tg th{background:#1B2A41;color:#fff}.trp table.tg td.n{text-align:start}'
           '.trp .upd{font-size:12px;color:#666;margin-top:8px}</style>')
    sub = ' · '.join([x for x in (category_line(m), ('موسم ' + m['season']) if m['season'] else '',
                                  m['name'], m['region']) if x])
    src = c.execute('select source_url from rosters where team_id=? and tournament_id=? and source_url is not null limit 1',
                    (team_id, TID)).fetchone()
    src_txt = ('المصدر: شيت الاتحاد الرسمي' if src else 'المصدر: الاتحاد المصري لكرة السلة')
    return (START + css + '<div class="trp" dir="rtl">'
            '<div class="th"><h2>قائمة فريق %s</h2><div class="s">%s</div></div>'
            '<h3>اللاعبات</h3><div class="tw3"><table class="tg"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            '%s'
            '<p class="upd">آخر تحديث للقائمة: ١٩ ديسمبر ٢٠٢٦ — %s</p></div>' % (E(title), E(sub), head, ''.join(body), staff_html, E(src_txt))
            + END)


PAGE_MAP = {44: 't-alex-ittihad-u14-girls-a', 39: 't-alex-smouha-u14-girls-a',
            38: 't-alex-el-gaish-u14-girls-a', 33: 't-alex-sporting-u14-girls-a'}


def resolve_path(t):
    """The DB slug is not the page file name; find the existing team page by club name + squad."""
    if t['id'] in PAGE_MAP:
        return os.path.join(ROOT, 'p', PAGE_MAP[t['id']] + '.html')
    direct = os.path.join(ROOT, 'p', (t['slug'] or '') + '.html')
    if t['slug'] and os.path.exists(direct):
        return direct
    club = (t['club'] or t['name_ar'] or '').strip()
    squad = (t['squad_label'] or '').strip().lower()
    cands = [f for f in os.listdir(os.path.join(ROOT, 'p'))
             if f.startswith('t-') and f.endswith('.html') and (('-u14-girls' in f) or True)]
    hits = []
    for f in cands:
        if squad and not re.search(r'-' + squad + r'\.html$', f):
            continue
        txt = open(os.path.join(ROOT, 'p', f), encoding='utf-8').read(6000)
        m = re.search(r"<h3 class='post-title entry-title'>(.*?)</h3>", txt, re.S)
        title = (m.group(1) if m else '')
        if club and club in title:
            hits.append(os.path.join(ROOT, 'p', f))
    return hits[0] if len(hits) == 1 else (hits[0] if hits else None)


def title_of(t):
    club = (t['club'] or t['name_ar'] or '').strip()
    squad = (t['squad_label'] or '').strip()
    return club + (' ' + squad if squad else '')


def apply(team_id):
    t = team_rows(team_id)
    if not t:
        return None
    path = resolve_path(t)
    if not path or not os.path.exists(path):
        return None
    s = open(path, encoding='utf-8').read()
    s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    b = block(team_id)
    if not b:
        return None
    anchor = "<div class='post-bottom'>"
    i = s.find(anchor)
    if i < 0:
        i = s.find('</article>')
    if i < 0:
        return None
    s = s[:i] + b + s[i:]
    s = re.sub(r"(<h3 class='post-title entry-title'>).*?(</h3>)", lambda m: m.group(1) + E(title_of(t)) + m.group(2), s, count=1)
    open(path, 'w', encoding='utf-8').write(s)
    return path


teams = [r['team_id'] for r in c.execute('select distinct team_id from rosters where tournament_id=?', (TID,))]
if ONLY:
    teams = [t for t in teams if t in ONLY]
for tid in teams:
    p = apply(tid)
    print('wrote' if p else 'skip', tid, p or '')
