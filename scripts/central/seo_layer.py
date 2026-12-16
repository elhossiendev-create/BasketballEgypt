# -*- coding: utf-8 -*-
"""One SEO layer for WBLA team pages: aliases (visible line + schema alternateName),
a grounded FAQ block (FAQPage), and internal links to the team's matches and the tournament.
Idempotent: <!--SEOALIAS--> <!--SEOFAQ--> <!--SEOLINKS--> and one <!--SEOSCHEMA--> block.
Usage: seo_layer.py ROOT [team_id ...]
"""
import html
import re, io, json, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
ONLY = [int(x) for x in sys.argv[2:] if x.isdigit()]
ALIAS = json.load(io.open(os.path.join(ROOT, 'data/seo/wbla-team-aliases.json'), encoding='utf-8'))
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
E = html.escape

TEAMS = {r['id']: dict(r) for r in db.execute(
    "select t.id, t.name_ar, t.name_en from teams t where t.id in (select team_a_id from matches where tournament_id=115 union select team_b_id from matches where tournament_id=115)")}
GROUP = {}
for r in db.execute("select m.team_a_id a, m.team_b_id b, g.name_ar gn from matches m join groups g on g.id=m.group_id where m.tournament_id=115"):
    GROUP[r['a']] = r['gn']; GROUP[r['b']] = r['gn']

def record(tid):
    rows = db.execute("""select m.id, m.match_date, m.status, m.score_a, m.score_b, m.is_walkover,
        m.team_a_id, m.team_b_id, ta.name_ar an, tb.name_ar bn
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.tournament_id=115 and (m.team_a_id=? or m.team_b_id=?) order by m.match_date, m.id""", (tid, tid)).fetchall()
    out = []
    for m in rows:
        home = m['team_a_id'] == tid
        if m['status'] == 'finished' and m['score_a'] is not None:
            own, opp = (m['score_a'], m['score_b']) if home else (m['score_b'], m['score_a'])
            out.append(dict(id=m['id'], date=m['match_date'], own=own, opp=opp, wo=m['is_walkover'],
                            opp_name=m['bn'] if home else m['an'], state='finished'))
        else:
            out.append(dict(id=m['id'], date=m['match_date'], own=None, opp=None, wo=0,
                            opp_name=m['bn'] if home else m['an'], state=m['status']))
    return out

def page_path(tid, lang):
    if lang == 'ar':
        for f in os.listdir(os.path.join(ROOT, 'p')):
            if f.startswith('wbla-club-') and f.endswith('.html'):
                s = io.open(os.path.join(ROOT, 'p', f), encoding='utf-8').read()
                if 'wbla-team-%d.html' % tid in s or '/en/p/wbla-team-%d.html' % tid in s:
                    return 'p/' + f
    else:
        p = 'en/p/wbla-team-%d.html' % tid
        if os.path.exists(os.path.join(ROOT, p)): return p
    return None

PAGE_CSS = """<style data-seopage='1'>
p.also-known,p.also-known *{line-height:1.9}
div.also-known{clear:both;position:relative;z-index:1}
p.langsw{clear:both}
div.faq{margin:8px 0 14px}
div.faq details{background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;margin:6px 0}
div.faq summary{font-weight:700;color:#1B2A41;cursor:pointer;line-height:1.9}
div.faq details[open] summary{color:#E8590C}
div.faq details p{margin:6px 0 2px;line-height:1.9;color:#1B2A41}
</style>"""

def alias_line(tid, lang):
    a = ALIAS.get(str(tid))
    if not a: return ''
    if lang == 'ar':
        items = []
        for k in ('ar', 'en', 'native', 'abbr'):
            items += [x for x in a.get(k, []) if x]
        items += [x for x in a.get('misspell', []) if x]
        seen, uniq = set(), []
        for x in items:
            if x.lower() not in seen:
                seen.add(x.lower()); uniq.append(x)
        ar = [x for x in uniq if re.search(r'[\u0600-\u06FF]', x)]
        la = [x for x in uniq if not re.search(r'[\u0600-\u06FF]', x)]
        body = '<span dir="rtl">%s</span>' % E(' · '.join(ar))
        if la: body += '<br><span dir="ltr" style="display:inline-block;color:#777">%s</span>' % E(' · '.join(la))
        return ('<!--SEOALIAS--><div class="also-known" style="font-size:14px;color:#555;margin:6px 0 10px">'
                '<b>يُعرف أيضًا بـ:</b> %s</div><!--/SEOALIAS-->' % body)
    items = []
    for k in ('en', 'native', 'abbr', 'ar'):
        items += [x for x in a.get(k, []) if x]
    seen, uniq = set(), []
    for x in items:
        if x.lower() not in seen:
            seen.add(x.lower()); uniq.append(x)
    ar = [x for x in uniq if re.search(r'[\u0600-\u06FF]', x)]
    la = [x for x in uniq if not re.search(r'[\u0600-\u06FF]', x)]
    body = '<span dir="ltr">%s</span>' % E(' · '.join(la))
    if ar: body += '<br><span dir="rtl" style="display:inline-block;color:#777">%s</span>' % E(' · '.join(ar))
    return ('<!--SEOALIAS--><div class="also-known" style="font-size:14px;color:#555;margin:6px 0 10px">'
            '<b>Also known as:</b> %s</div><!--/SEOALIAS-->' % body)

def faq_block(tid, lang):
    rec = record(tid)
    played = [r for r in rec if r['state'] == 'finished']
    wins = [r for r in played if r['own'] > r['opp']]
    grp = GROUP.get(tid, '')
    qa = []
    if lang == 'ar':
        qa.append(('في أي مجموعة يلعب الفريق في WBLA 2026؟', 'في %s ببطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) في القاهرة.' % grp if grp else 'المجموعة مش محددة في سجلات البطولة.'))
        if played:
            qa.append(('كام مباراة لعب الفريق في دور المجموعات؟', 'لعب %d مباريات، فاز في %d وخسر في %d.' % (len(played), len(wins), len(played) - len(wins))))
            last = played[-1]
            qa.append(('آخر نتيجة للفريق كانت إيه؟', '%s — %s %d مقابل %d.' % (last['date'], last['opp_name'], last['own'], last['opp'])))
        else:
            qa.append(('كام مباراة لعب الفريق لحد الآن؟', 'لسه مفيش نتايج مسجلة للفريق في دور المجموعات.'))
        qa.append(('إمتى بيلعب الفريق مباراته الجاية؟', 'الماتشات القادمة معلنة على صفحة مباريات البطولة، وبتتحدث أول ما فيبا تنشر المواعيد.'))
        head = 'أسئلة شائعة'
    else:
        qa.append(('Which group does the team play in at WBLA 2026?', 'Group %s of the FIBA Women\'s Basketball League Africa 2026 (WBLA) in Cairo.' % grp.split()[-1] if grp else 'The group is not set in the tournament records.'))
        if played:
            qa.append(('How many group games has the team played?', '%d games: %d wins and %d losses.' % (len(played), len(wins), len(played) - len(wins))))
            last = played[-1]
            qa.append(('What was the team\'s latest result?', '%s — %s %d-%d.' % (last['date'], last['opp_name'], last['own'], last['opp'])))
        else:
            qa.append(('How many games has the team played so far?', 'No group-phase results recorded for the team yet.'))
        qa.append(('When is the team\'s next game?', 'Upcoming games are listed on the tournament matches page and update as soon as FIBA publishes the times.'))
        head = 'Frequently asked questions'
    visible = '<!--SEOFAQ--><h2>%s</h2><div class="faq">%s</div><!--/SEOFAQ-->' % (head, ''.join(
        '<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in qa))
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return visible, schema

def links_block(tid, lang):
    rec = record(tid)
    if lang == 'ar':
        items = ''.join('<li><a href="wbla-match-%d.html">%s — %s</a></li>' % (r['id'], r['date'], E(r['opp_name'])) for r in rec[:6])
        return ('<!--SEOLINKS--><h2>مباريات الفريق في البطولة</h2><ul style="line-height:1.9">%s</ul>'
                '<p><a href="wbla-2026.html">صفحة بطولة WBLA 2026</a> · <a href="wbla-2026-matches.html">كل المباريات</a> · '
                '<a href="wbla-2026-results.html">النتائج والترتيب</a></p><!--/SEOLINKS-->') % items
    items = ''.join('<li><a href="wbla-match-%d.html">%s — %s</a></li>' % (r['id'], r['date'], E(r['opp_name'])) for r in rec[:6])
    return ('<!--SEOLINKS--><h2>The team\'s tournament games</h2><ul style="line-height:1.9">%s</ul>'
            '<p><a href="wbla-2026.html">WBLA 2026 tournament page</a> · <a href="wbla-2026-matches.html">All matches</a> · '
            '<a href="wbla-2026-results.html">Results and standings</a></p><!--/SEOLINKS-->') % items

def apply(tid, lang):
    p = page_path(tid, lang)
    if not p: print('no page for', tid, lang); return False
    path = os.path.join(ROOT, p)
    s = io.open(path, encoding='utf-8').read()
    al, faq, links = alias_line(tid, lang), None, links_block(tid, lang)
    faq_vis, faq_schema = faq_block(tid, lang)
    # alias right after the h1
    if '<!--SEOALIAS-->' in s:
        s = re.sub(r'<!--SEOALIAS-->.*?<!--/SEOALIAS-->', al, s, count=1, flags=re.S)
    else:
        m = re.search(r'</h1>', s)
        if m: s = s[:m.end()] + al + s[m.end():]
    # faq + links before the closing of the content wrapper (before </body>)
    for marker, block in (('SEOFAQ', faq_vis), ('SEOLINKS', links)):
        if '<!--%s-->' % marker in s:
            s = re.sub(r'<!--%s-->.*?<!--/%s-->' % (marker, marker), block, s, count=1, flags=re.S)
        else:
            anchor = s.find('<style data-socftr')
            if anchor < 0: anchor = s.find('<footer')
            if anchor > 0: s = s[:anchor] + block + s[anchor:]
            else: s = s.replace('</body>', block + '</body>', 1)
    # schema: alternateName on SportsTeam + FAQPage
    a = ALIAS.get(str(tid), {})
    alts = [x for k in ('ar', 'en', 'native', 'abbr') for x in a.get(k, []) if x]
    s = re.sub(r'<!--SEOSCHEMA-->.*?<!--/SEOSCHEMA-->', '', s, flags=re.S)
    payload = {"@context": "https://schema.org", "@graph": [
        {"@type": "SportsTeam", "name": TEAMS[tid]['name_en'] or TEAMS[tid]['name_ar'],
         "alternateName": alts, "sport": "Basketball"},
        faq_schema]}
    block = '<!--SEOSCHEMA--><script type="application/ld+json">%s</script><!--/SEOSCHEMA-->' % json.dumps(payload, ensure_ascii=False)
    s = s.replace('</head>', block + '</head>', 1)
    if "data-seopage='1'" not in s:
        s = s.replace('</head>', PAGE_CSS + '</head>', 1)
    io.open(path, 'w', encoding='utf-8').write(s)
    return True

n = 0
for tid in TEAMS:
    if ONLY and tid not in ONLY: continue
    for lang in ('ar', 'en'):
        if apply(tid, lang): n += 1
print('pages updated:', n)
