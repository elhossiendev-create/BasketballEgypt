# -*- coding: utf-8 -*-
"""Rebuild the WBLA 2026 match/results sections from the database, in Arabic, English and French.

Every number comes from the matches table (tournament 115); nothing is hard-coded and nothing is
invented: a match without a score is simply listed under the fixtures, and a fixture without a
published time shows no time. The site chrome of each page is kept (the <article> body is the only
part rewritten), and the same block is added to the three tournament hubs.

Usage: wbla_pages_sync.py ROOT [--dry]
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
TID = 115
DB = '/tmp/central/multi_v3.db'
E = html.escape

AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
FR_M = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
FR_D = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
EN_M = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
EN_D = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

FR_ROUND = {'Quarter-Finals': 'Quarts de finale', 'Semi-Finals': 'Demi-finales',
            '5th-8th Classification': 'Classement 5e-8e', 'Classification 9-10': 'Classement 9e-10e',
            'Final': 'Finale', 'Third Place': 'Match pour la 3e place',
            '5th-6th Place': 'Match pour la 5e place', '7th-8th Place': 'Match pour la 7e place'}

L = {
 'ar': dict(results='p/wbla-2026-results.html', matches='p/wbla-2026-matches.html', hub='p/wbla-2026.html',
   h1_results='نتائج مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026',
   h1_matches='مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026',
   sub='WBLA 2026 · القاهرة · ١١ – ٢٠ ديسمبر ٢٠٢٦',
   latest='آخر النتائج', fixtures='المباريات القادمة',
   th_date='التاريخ', th_time='الوقت', th_round='الدور', th_match='المباراة', th_score='النتيجة',
   src='الأرقام من قاعدة بيانات الموقع ومصدرها منصة فيبا الرسمية للبطولة.',
   nav=[('wbla-2026.html', 'صفحة البطولة'), ('wbla-2026-standings.html', 'الترتيب'),
        ('wbla-2026-matches.html', 'المباريات'), ('wbla-2026-results.html', 'النتائج'),
        ('wbla-2026-teams.html', 'الفرق')],
   link='wbla-match-%d.html', walkover='بالانسحاب'),
 'en': dict(results='en/p/en-wbla-2026-results.html', matches='en/p/en-wbla-2026-schedule.html', hub='en/p/en-wbla-2026.html',
   h1_results="WBLA 2026 results", h1_matches="WBLA 2026 schedule",
   sub='FIBA Women\'s Basketball League Africa 2026 · Cairo · 11-20 December 2026',
   latest='Latest results', fixtures='Fixtures',
   th_date='Date', th_time='Time', th_round='Round', th_match='Game', th_score='Score',
   src='Numbers come from the site database, sourced from the official FIBA competition platform.',
   nav=[('en-wbla-2026.html', 'Tournament hub'), ('en-wbla-2026-standings.html', 'Standings'),
        ('en-wbla-2026-schedule.html', 'Schedule'), ('en-wbla-2026-results.html', 'Results'),
        ('en-wbla-2026-teams.html', 'Teams')],
   link='wbla-match-%d.html', walkover='walkover'),
 'fr': dict(results='fr/p/wbla-2026-resultats.html', matches='fr/p/wbla-2026-matchs.html', hub='fr/p/wbla-2026.html',
   h1_results='Résultats du WBLA 2026', h1_matches='Programme du WBLA 2026',
   sub='FIBA Women\'s Basketball League Africa 2026 · Le Caire · 11-20 décembre 2026',
   latest='Derniers résultats', fixtures='Programme',
   th_date='Date', th_time='Heure', th_round='Tour', th_match='Match', th_score='Score',
   src='Les chiffres viennent de la base du site, alimentée par la plateforme officielle de la FIBA.',
   nav=[('wbla-2026.html', 'Page du tournoi'), ('wbla-2026-classement.html', 'Classement'),
        ('wbla-2026-matchs.html', 'Programme'), ('wbla-2026-resultats.html', 'Résultats')],
   link='wbla-match-%d.html', walkover='forfait'),
}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = [dict(r) for r in db.execute("""
    SELECT m.id, m.match_date, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover,
           m.round_ar, m.round_en, m.group_id,
           ta.name_ar a_ar, ta.name_en a_en, tb.name_ar b_ar, tb.name_en b_en
      FROM matches m JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
     WHERE m.tournament_id = ? AND m.status IN ('finished', 'scheduled')
     ORDER BY m.match_date, COALESCE(m.match_time, '99:99'), m.id""", (TID,))]
GROUP_LETTER = {}
for r in db.execute("select g.id, g.ordinal from groups g join stages s on s.id=g.stage_id where s.tournament_id=?", (TID,)):
    GROUP_LETTER[r['id']] = 'ABCDEFGH'[r['ordinal'] - 1] if r['ordinal'] and r['ordinal'] <= 8 else str(r['ordinal'])


def fdate(d, lang):
    dt = datetime.date.fromisoformat(d)
    if lang == 'ar':
        return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, AR_M[dt.month - 1], dt.year)
    if lang == 'fr':
        return '%s %d %s %d' % (FR_D[dt.weekday()], dt.day, FR_M[dt.month - 1], dt.year)
    return '%d %s %d' % (dt.day, EN_M[dt.month - 1], dt.year)


def ftime(t, lang):
    if not t:
        return ''
    h, mi = int(t[:2]), t[3:5]
    if lang == 'ar':
        return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mi, 'م' if h >= 12 else 'ص')
    if lang == 'fr':
        return '%dh%s' % (h, mi)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mi, 'PM' if h >= 12 else 'AM')


def round_label(m, lang):
    if lang == 'ar':
        if m['round_ar']:
            return m['round_ar']
        return 'المجموعة %s' % GROUP_LETTER.get(m['group_id'], '—')
    rn = m['round_en']
    if rn:
        return FR_ROUND.get(rn, rn) if lang == 'fr' else rn
    return ('Groupe %s' if lang == 'fr' else 'Group %s') % GROUP_LETTER.get(m['group_id'], '—')


def names(m, lang):
    return (m['a_ar'], m['b_ar']) if lang == 'ar' else (m['a_en'], m['b_en'])


def match_cell(m, lang, base, inline_score=True):
    a, b = names(m, lang)
    href = base + '/' + (L[lang]['link'] % m['id'])
    inside = '<b dir="ltr">%s - %s</b>' % (m['score_a'], m['score_b']) if (inline_score and m['status'] == 'finished' and m['score_a'] is not None) else ''
    wo = ' <small>(%s)</small>' % L[lang]['walkover'] if m['is_walkover'] else ''
    line = '%s %s %s' % (E(a), inside, E(b))
    if os.path.exists(os.path.join(ROOT, base, L[lang]['link'] % m['id'])):
        return '<a class="wb-a" href="%s">%s</a>%s' % (L[lang]['link'] % m['id'], line, wo)
    return line + wo


CSS = ('<style>.wbs2{max-width:1000px;margin:0 auto;direction:%s}.wbs2 h1{font-size:26px;color:#1B2A41;margin:6px 0}'
       '.wbs2 .s2{color:#555;font-size:15px;margin:0 0 10px}.wbs2 .nv{font-size:14px;line-height:2;margin:0 0 14px}'
       '.wbs2 h2{font-size:20px;color:#E8590C;margin:20px 0 8px}'
       '.wbs2 table{width:100%%;border-collapse:collapse;font-size:15px}'
       '.wbs2 th{background:#1B2A41;color:#fff;text-align:start;padding:7px 6px;font-weight:700}'
       '.wbs2 td{border-bottom:1px solid #e6ded4;padding:7px 6px;vertical-align:top}'
       '.wbs2 tr:nth-child(even) td{background:#FFF9F2}.wbs2 .ft{font-size:13px;color:#555;margin:14px 0 0}'
       '.wbs2 td.d{white-space:nowrap}'
       '.wbs2 .wbm{display:none}'
       '.wbs2 .wmc{border:1px solid #E8590C;border-radius:12px;background:#FFF9F2;padding:9px 12px;margin:0 0 8px}'
       '.wbs2 .wmd{font-size:13px;color:#555;font-weight:700}'
       '.wbs2 .wmr{font-size:12.5px;color:#E8590C;font-weight:800;margin:2px 0 4px}'
       '.wbs2 .wmt{font-size:15px;line-height:1.7}'
       '@media(max-width:700px){.wbs2 table{display:none}.wbs2 .wbm{display:block}}</style>')


def table(matches, lang, base, with_time):
    h = L[lang]
    head = '<tr><th>%s</th>%s<th>%s</th><th>%s</th>%s</tr>' % (
        h['th_date'], ('<th>%s</th>' % h['th_time']) if with_time else '', h['th_round'], h['th_match'],
        '' if with_time else '<th>%s</th>' % h['th_score'])
    body = []
    for m in matches:
        cells = ['<td class="d">%s</td>' % fdate(m['match_date'], lang)]
        if with_time:
            cells.append('<td class="d">%s</td>' % ftime(m['match_time'], lang))
        cells.append('<td>%s</td>' % E(round_label(m, lang)))
        cells.append('<td>%s</td>' % match_cell(m, lang, base, inline_score=with_time))
        if not with_time:
            cells.append('<td dir="ltr">%s</td>' % ('<b>%s - %s</b>' % (m['score_a'], m['score_b'])
                                                    if m['status'] == 'finished' and m['score_a'] is not None else ''))
        body.append('<tr>%s</tr>' % ''.join(cells))
    cards = []
    for m in matches:
        meta = fdate(m['match_date'], lang) + ((' · ' + ftime(m['match_time'], lang)) if with_time else '')
        cards.append('<div class="wmc"><div class="wmd">%s</div><div class="wmr">%s</div><div class="wmt">%s</div></div>'
                     % (E(meta), E(round_label(m, lang)), match_cell(m, lang, base, inline_score=True)))
    return ('<table><thead>%s</thead><tbody>%s</tbody></table><div class="wbm">%s</div>'
            % (head, ''.join(body), ''.join(cards)))


def body_for(lang, base, kind):
    h = L[lang]
    dirn = 'rtl' if lang == 'ar' else 'ltr'
    fin = sorted([m for m in rows if m['status'] == 'finished' and m['score_a'] is not None],
                 key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True)
    up = [m for m in rows if m['status'] == 'scheduled']
    nav = ' · '.join('<a class="wb-a" href="%s">%s</a>' % (u, E(t)) for u, t in h['nav'])
    parts = [CSS % dirn, '<div class="wbs2" dir="%s">' % dirn,
             '<h1>%s</h1>' % E(h['h1_results'] if kind == 'results' else h['h1_matches']),
             '<p class="s2">%s</p>' % E(h['sub']), '<p class="nv">%s</p>' % nav]
    if kind == 'matches':
        parts += ['<h2>%s</h2>' % E(h['fixtures']), table(up, lang, base, True),
                  '<h2>%s</h2>' % E(h['latest']), table(fin, lang, base, False)]
    else:
        parts += ['<h2>%s</h2>' % E(h['latest']), table(fin, lang, base, False),
                  '<h2>%s</h2>' % E(h['fixtures']), table(up, lang, base, True)]
    parts += ['<p class="ft">%s</p>' % E(h['src']), '</div>']
    return '\n'.join(parts)


def set_head(s, lang, path, title, desc):
    langtag = lang
    canon = 'https://egybasketball.com/' + path
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(title), s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % E(desc), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % canon, s, count=1)
    s = re.sub(r'property="og:url" content="[^"]*"', 'property="og:url" content="%s"' % canon, s, count=1)
    s = re.sub(r'property="og:title" content="[^"]*"', 'property="og:title" content="%s"' % E(title), s, count=1)
    s = re.sub(r'property="og:description" content="[^"]*"', 'property="og:description" content="%s"' % E(desc), s, count=1)
    s = re.sub(r'name="twitter:title" content="[^"]*"', 'name="twitter:title" content="%s"' % E(title), s, count=1)
    s = re.sub(r'name="twitter:description" content="[^"]*"', 'name="twitter:description" content="%s"' % E(desc), s, count=1)
    return s


def rewrite(path, body):
    full = os.path.join(ROOT, path)
    s = io.open(full, encoding='utf-8').read()
    a = s.find('<article')
    a = s.find('>', a) + 1
    z = s.find('</article>')
    if a > 0 and z > a:
        out = s[:a] + body + s[z:]
    else:
        # French shells were built head-first and never closed the <article>: their content runs
        # from the page banner to the FAQ block that closes the article.
        i = a if a > 0 else s.find('<div class="wb-h">')
        j = s.find('<!--WFAQ-->')
        if i < 0 or j < i:
            raise SystemExit('no content region in ' + path)
        out = s[:i] + body + s[j:]
    if not DRY:
        io.open(full, 'w', encoding='utf-8').write(out)
    return len(out)


report = []
for lang, cfg in L.items():
    base = os.path.dirname(cfg['results'])
    for kind in ('results', 'matches'):
        p = cfg[kind]
        title = (cfg['h1_results'] if kind == 'results' else cfg['h1_matches'])
        desc = {'ar': 'كل نتائج ومباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة، محدَّثة من قاعدة بيانات الموقع.',
                'en': 'Every WBLA 2026 result and fixture in Cairo, updated from the site database.',
                'fr': 'Tous les résultats et le programme du WBLA 2026 au Caire, mis à jour depuis la base du site.'}[lang]
        n = rewrite(p, body_for(lang, base, kind))
        full = os.path.join(ROOT, p)
        s = set_head(io.open(full, encoding='utf-8').read(), lang, p, title, desc)
        if not DRY:
            io.open(full, 'w', encoding='utf-8').write(s)
        report.append((p, n))
print('wbla_pages_sync:', ', '.join('%s %d' % r for r in report))


def hub_block(lang):
    """A compact latest-results / fixtures block for the tournament hub, rebuilt from the DB."""
    h = L[lang]
    base = os.path.dirname(h['hub'])
    fin = sorted([m for m in rows if m['status'] == 'finished' and m['score_a'] is not None],
                 key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True)[:6]
    up = [m for m in rows if m['status'] == 'scheduled']
    dirn = 'rtl' if lang == 'ar' else 'ltr'
    return ('<!--WBLASYNC-->' + (CSS % dirn) + '<div class="wbs2" dir="' + dirn + '">'
            + '<h2>' + E(h['latest']) + '</h2>' + table(fin, lang, base, False)
            + '<h2>' + E(h['fixtures']) + '</h2>' + table(up, lang, base, True)
            + '</div><!--/WBLASYNC-->')


for lang, cfg in L.items():
    full = os.path.join(ROOT, cfg['hub'])
    if not os.path.exists(full):
        print('hub missing', cfg['hub'])
        continue
    s = io.open(full, encoding='utf-8').read()
    s = re.sub(r'<!--WBLASYNC-->.*?<!--/WBLASYNC-->\s*', '', s, flags=re.S)
    block = hub_block(lang)
    for anchor in ('<!--WFAQ-->', '</article>', '</body>'):
        k = s.find(anchor)
        if k > 0:
            s = s[:k] + block + s[k:]
            break
    if not DRY:
        io.open(full, 'w', encoding='utf-8').write(s)
    print('hub updated', cfg['hub'])
