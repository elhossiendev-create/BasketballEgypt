# -*- coding: utf-8 -*-
"""WBLA SEO layer for ar/en/fr team pages: alias line, city/country sentence,
FAQ block, internal links, JSON-LD (SportsTeam+address, FAQPage, BreadcrumbList), keywords.
Idempotent markers: SEOALIAS SEOCITY SEOFAQ SEOLINKS SEOSCHEMA SEOKEYWORDS.
Usage: seo_layer3.py ROOT [lang ...]
"""
import html, io, json, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
LANGS = [x for x in sys.argv[2:] if x in ('ar', 'en', 'fr')] or ['ar', 'en', 'fr']
ALIAS = json.load(io.open(os.path.join(ROOT, 'data/seo/wbla-team-aliases.json'), encoding='utf-8'))
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
E = html.escape

TEAMS = {r['id']: dict(r) for r in db.execute(
    "select t.id, t.name_ar, t.name_en from teams t where t.id in (select team_a_id from matches where tournament_id=115 union select team_b_id from matches where tournament_id=115)")}
GROUP = {}
for r in db.execute("select m.team_a_id a, m.team_b_id b, g.name_ar gn, g.ordinal go from matches m join groups g on g.id=m.group_id where m.tournament_id=115"):
    GROUP[r['a']] = (r['gn'], 'A' if r['go'] == 1 else 'B' if r['go'] == 2 else 'C' if r['go'] == 3 else str(r['go']))
    GROUP[r['b']] = GROUP[r['a']]

L = {
 'ar': dict(alias='يُعرف أيضًا بـ:', faq='أسئلة شائعة', links='مباريات الفريق في البطولة',
            tour=[('wbla-2026.html', 'صفحة بطولة WBLA 2026'), ('wbla-2026-matches.html', 'كل المباريات'), ('wbla-2026-results.html', 'النتائج والترتيب')],
            city='فريق %s من مدينة %s، %s، ويلعب في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) بالقاهرة.',
            cityonly='فريق %s من %s، ويلعب في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) بالقاهرة.'),
 'en': dict(alias='Also known as:', faq='Frequently asked questions', links="The team's games in the tournament",
            tour=[('wbla-2026.html', 'WBLA 2026 hub'), ('wbla-2026-matches.html', 'All matches'), ('wbla-2026-results.html', 'Results and standings')],
            city='%s are based in %s, %s, and play in the FIBA Women\'s Basketball League Africa 2026 (WBLA) in Cairo.',
            cityonly='%s are from %s and play in the FIBA Women\'s Basketball League Africa 2026 (WBLA) in Cairo.'),
 'fr': dict(alias='Également connu sous:', faq='Questions fréquentes', links='Les matchs de l\'équipe dans le tournoi',
            tour=[('wbla-2026.html', 'Page de la WBLA 2026'), ('wbla-2026-matchs.html', 'Tous les matchs'), ('wbla-2026-calendrier.html', 'Calendrier'), ('wbla-2026-classement.html', 'Classement'), ('wbla-2026-resultats.html', 'Résultats')],
            city='%s est basé à %s, %s, et participe à la FIBA Women\'s Basketball League Africa 2026 (WBLA) au Caire.',
            cityonly='%s est basé en %s et participe à la FIBA Women\'s Basketball League Africa 2026 (WBLA) au Caire.'),
}

def record(tid):
    rows = db.execute("""select m.id, m.match_date, m.status, m.score_a, m.score_b, m.team_a_id, m.team_b_id,
        ta.name_ar an, tb.name_ar bn, ta.name_en ae, tb.name_en be
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.tournament_id=115 and (m.team_a_id=? or m.team_b_id=?) order by m.match_date, m.id""", (tid, tid)).fetchall()
    out = []
    for m in rows:
        home = m['team_a_id'] == tid
        opp_ar = m['bn'] if home else m['an']; opp_en = m['be'] if home else m['ae']
        if m['status'] == 'finished' and m['score_a'] is not None:
            own, opp = (m['score_a'], m['score_b']) if home else (m['score_b'], m['score_a'])
            out.append(dict(id=m['id'], date=m['match_date'], own=own, opp=opp, opp_ar=opp_ar, opp_en=opp_en, state='finished'))
        else:
            out.append(dict(id=m['id'], date=m['match_date'], own=None, opp=None, opp_ar=opp_ar, opp_en=opp_en, state=m['status']))
    return out

def page_path(tid, lang):
    if lang == 'ar':
        for f in sorted(os.listdir(os.path.join(ROOT, 'p'))):
            if f.startswith('wbla-club-') and f.endswith('.html'):
                s = io.open(os.path.join(ROOT, 'p', f), encoding='utf-8').read()
                if 'wbla-team-%d.html' % tid in s:
                    return 'p/' + f
        return None
    if lang == 'en':
        p = 'en/p/wbla-team-%d.html' % tid
        return p if os.path.exists(os.path.join(ROOT, p)) else None
    for f in sorted(os.listdir(os.path.join(ROOT, 'fr/p'))):
        if f.startswith('equipe-') and f.endswith('.html'):
            s = io.open(os.path.join(ROOT, 'fr/p', f), encoding='utf-8').read()
            if 'wbla-team-%d.html' % tid in s:
                return 'fr/p/' + f
    return None

def alias_block(tid, lang):
    a = ALIAS.get(str(tid)) or {}
    if lang == 'fr':
        keys = ('fr', 'en', 'native', 'abbr', 'ar')
    elif lang == 'ar':
        keys = ('ar', 'en', 'native', 'abbr', 'misspell')
    else:
        keys = ('en', 'native', 'abbr', 'ar')
    items = [x for k in keys for x in a.get(k, []) if x]
    seen, uniq = set(), []
    for x in items:
        if x.lower() not in seen:
            seen.add(x.lower()); uniq.append(x)
    ar = [x for x in uniq if re.search(r'[\u0600-\u06FF]', x)]
    la = [x for x in uniq if not re.search(r'[\u0600-\u06FF]', x)]
    first, second = (ar, la) if lang == 'ar' else (la, ar)
    body = '<span dir="%s">%s</span>' % ('rtl' if lang == 'ar' else 'ltr', E(' · '.join(first)))
    if second:
        body += '<br><span dir="%s" style="display:inline-block;opacity:.85">%s</span>' % ('ltr' if lang == 'ar' else 'rtl', E(' · '.join(second)))
    return ('<!--SEOALIAS--><div class="also-known" style="font-size:14px;color:inherit;opacity:.92;margin:6px 0 10px">'
            '<b>%s</b> %s</div><!--/SEOALIAS-->' % (L[lang]['alias'], body))

def city_block(tid, lang):
    a = ALIAS.get(str(tid)) or {}
    city = a.get('city') or {}
    country = a.get('country') or {}
    name = {'ar': TEAMS[tid]['name_ar'], 'en': TEAMS[tid]['name_en'], 'fr': TEAMS[tid]['name_en']}[lang]
    if city:
        sent = L[lang]['city'] % (name, city.get(lang, city.get('en')), country.get(lang, country.get('en')))
    else:
        sent = L[lang]['cityonly'] % (name, country.get(lang, country.get('en')))
    return '<!--SEOCITY--><p class="seo-city" style="font-size:15px;color:inherit;opacity:.95;margin:8px 0 12px;line-height:1.9">%s</p><!--/SEOCITY-->' % E(sent)

def faq_block(tid, lang):
    rec = record(tid); played = [r for r in rec if r['state'] == 'finished']
    wins = [r for r in played if r['own'] > r['opp']]
    grp_ar, grp_en = GROUP.get(tid, ('', ''))
    qa = []
    if lang == 'ar':
        qa.append(('في أي مجموعة يلعب الفريق في WBLA 2026؟', 'في %s ببطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) في القاهرة.' % grp_ar))
        if played:
            last = played[-1]
            qa.append(('كام مباراة لعب الفريق في دور المجموعات؟', 'لعب %d مباريات، فاز في %d وخسر في %d.' % (len(played), len(wins), len(played) - len(wins))))
            qa.append(('آخر نتيجة للفريق كانت إيه؟', '%s — %s %d مقابل %d.' % (last['date'], last['opp_ar'], last['own'], last['opp'])))
        else:
            qa.append(('كام مباراة لعب الفريق لحد الآن؟', 'لسه مفيش نتايج مسجلة للفريق في دور المجموعات.'))
        qa.append(('إمتى بيلعب الفريق مباراته الجاية؟', 'الماتشات القادمة معلنة على صفحة مباريات البطولة، وبتتحدث أول ما فيبا تنشر المواعيد.'))
    elif lang == 'en':
        qa.append(('Which group does the team play in at WBLA 2026?', 'Group %s of the FIBA Women\'s Basketball League Africa 2026 (WBLA) in Cairo.' % grp_en))
        if played:
            last = played[-1]
            qa.append(('How many group games has the team played?', '%d games: %d wins and %d losses.' % (len(played), len(wins), len(played) - len(wins))))
            qa.append(('What was the team\'s latest result?', '%s — %s %d-%d.' % (last['date'], last['opp_en'], last['own'], last['opp'])))
        else:
            qa.append(('How many games has the team played so far?', 'No group-phase results recorded for the team yet.'))
        qa.append(('When is the team\'s next game?', 'Upcoming games are listed on the tournament matches page and update as soon as FIBA publishes the times.'))
    else:
        qa.append(('Dans quel groupe joue cette équipe à la WBLA 2026 ?', 'Groupe %s de la FIBA Women\'s Basketball League Africa 2026 (WBLA) au Caire.' % grp_en))
        if played:
            last = played[-1]
            qa.append(('Combien de matchs de groupe l\'équipe a-t-elle joué ?', '%d matchs : %d victoires et %d défaites.' % (len(played), len(wins), len(played) - len(wins))))
            qa.append(('Quel a été le dernier résultat de l\'équipe ?', '%s — %s %d-%d.' % (last['date'], last['opp_en'], last['own'], last['opp'])))
        else:
            qa.append(('Combien de matchs l\'équipe a-t-elle joués jusqu\'ici ?', 'Aucun résultat de phase de groupes enregistré pour cette équipe.'))
        qa.append(('Quand se joue le prochain match de l\'équipe ?', 'Les prochains matchs sont publiés sur la page des matchs du tournoi et mis à jour dès que la FIBA annonce les horaires.'))
    visible = '<!--SEOFAQ--><h2>%s</h2><div class="faq">%s</div><!--/SEOFAQ-->' % (L[lang]['faq'], ''.join(
        '<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in qa))
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return visible, schema

def links_block(tid, lang):
    rec = record(tid)
    dirp = 'fr/p/' if lang == 'fr' else ('en/p/' if lang == 'en' else 'p/')
    lis = ''
    for r in rec:
        target = 'wbla-match-%d.html' % r['id']
        if not os.path.exists(os.path.join(ROOT, dirp, target)):
            continue
        opp = r['opp_ar'] if lang == 'ar' else r['opp_en']
        lis += '<li><a href="%s">%s — %s</a></li>' % (target, r['date'], E(opp))
    tour = ' · '.join('<a href="%s">%s</a>' % (u, t) for u, t in L[lang]['tour'] if os.path.exists(os.path.join(ROOT, dirp, u)))
    if not lis and not tour:
        return ''
    return '<!--SEOLINKS--><h2>%s</h2>%s<p>%s</p><!--/SEOLINKS-->' % (
        L[lang]['links'], ('<ul style="line-height:1.9">%s</ul>' % lis) if lis else '', tour)

PAGE_CSS = """<style data-seopage='1'>
div.also-known{clear:both;position:relative;z-index:1;line-height:1.9}
p.langsw{clear:both}
p.seo-city{clear:both}
.wb-h div.also-known,.wb-h p.seo-city{color:#FFF4E8}
div.faq{margin:8px 0 14px}
div.faq details{background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;margin:6px 0}
div.faq summary{font-weight:700;color:#1B2A41;cursor:pointer;line-height:1.9}
div.faq details[open] summary{color:#E8590C}
div.faq details p{margin:6px 0 2px;line-height:1.9;color:#1B2A41}
</style>"""

def head_insert(s, block):
    if '</head>' in s:
        return s.replace('</head>', block + '</head>', 1)
    i = s.find('<body')
    if i > 0:
        return s[:i] + block + s[i:]
    return block + s

def insert_after_h1(s, block):
    m = re.search(r'</h1>', s)
    return s[:m.end()] + block + s[m.end():] if m else s

def put(s, marker, block, anchor_before_footer=True):
    if '<!--%s-->' % marker in s:
        return re.sub(r'<!--%s-->.*?<!--/%s-->' % (marker, marker), lambda m: block, s, count=1, flags=re.S)
    if anchor_before_footer:
        for a in ('<style data-socftr', '<footer'):
            i = s.find(a)
            if i > 0:
                return s[:i] + block + s[i:]
    return s.replace('</body>', block + '</body>', 1)

def apply(tid, lang):
    p = page_path(tid, lang)
    if not p: print('missing page', tid, lang); return False
    path = os.path.join(ROOT, p)
    s = io.open(path, encoding='utf-8').read()
    al = alias_block(tid, lang); ct = city_block(tid, lang)
    faq_vis, faq_schema = faq_block(tid, lang); lk = links_block(tid, lang)
    if '<!--SEOALIAS-->' in s:
        s = re.sub(r'<!--SEOALIAS-->.*?<!--/SEOALIAS-->', lambda m: al, s, count=1, flags=re.S)
    else:
        s = insert_after_h1(s, al)
    if '<!--SEOCITY-->' in s:
        s = re.sub(r'<!--SEOCITY-->.*?<!--/SEOCITY-->', lambda m: ct, s, count=1, flags=re.S)
    else:
        s = re.sub(r'(<!--SEOALIAS-->.*?<!--/SEOALIAS-->)', lambda m: m.group(1) + ct, s, count=1, flags=re.S)
    s = put(s, 'SEOFAQ', faq_vis)
    if lk: s = put(s, 'SEOLINKS', lk)
    a = ALIAS.get(str(tid)) or {}
    alts = [x for k in ('ar', 'en', 'native', 'abbr', 'fr') for x in a.get(k, []) if x]
    city = a.get('city') or {}; country = a.get('country') or {}
    team = {"@type": "SportsTeam", "name": TEAMS[tid]['name_en'] or TEAMS[tid]['name_ar'],
            "alternateName": alts, "sport": "Basketball"}
    addr = {}
    if city: addr["addressLocality"] = city.get('en')
    if country: addr["addressCountry"] = country.get('en')
    if addr:
        addr["@type"] = "PostalAddress"; team["address"] = addr
        team["location"] = {"@type": "Place", "name": city.get('en') or country.get('en'), "address": addr}
    payload = {"@context": "https://schema.org", "@graph": [team, faq_schema]}
    s = re.sub(r'<!--SEOSCHEMA-->.*?<!--/SEOSCHEMA-->', '', s, flags=re.S)
    # drop any other SportsTeam-only block on the page (ours from earlier passes or the page generator)
    def _drop_old(m):
        b = m.group(1)
        if '"SportsTeam"' in b and '"FAQPage"' not in b and '"SportsEvent"' not in b and '"ItemList"' not in b:
            return ''
        return m.group(0)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _drop_old, s, flags=re.S)
    s = head_insert(s, '<!--SEOSCHEMA--><script type="application/ld+json">%s</script><!--/SEOSCHEMA-->' % json.dumps(payload, ensure_ascii=False))
    if lang == 'ar':
        kws = ', '.join([TEAMS[tid]['name_ar'], TEAMS[tid]['name_en']] + alts[:6] + [x for x in (city.get(lang), country.get(lang)) if x] + ['WBLA 2026'])
    else:
        latin = [x for x in alts if not re.search(r'[\u0600-\u06FF]', x)]
        kws = ', '.join([TEAMS[tid]['name_en']] + latin[:8] + [x for x in (city.get('en'), country.get('en')) if x] + ['WBLA 2026'])
    kw = '<!--SEOKEYWORDS--><meta name="keywords" content="%s"><!--/SEOKEYWORDS-->' % E(kws)
    s = re.sub(r'<!--SEOKEYWORDS-->.*?<!--/SEOKEYWORDS-->', '', s, flags=re.S)
    s = head_insert(s, kw)
    if "data-seopage='1'" not in s:
        s = head_insert(s, PAGE_CSS)
    io.open(path, 'w', encoding='utf-8').write(s)
    return True

n = 0
for tid in TEAMS:
    for lang in LANGS:
        if apply(tid, lang): n += 1
print('pages updated:', n)
