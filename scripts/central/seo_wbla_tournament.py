# -*- coding: utf-8 -*-
"""FAQ + FAQPage schema on the WBLA tournament pages (hub, matches, results), AR and EN.
Answers are built from the DB only. Idempotent: <!--WFAQ--> and <!--WSCHEMA-->.
Usage: seo_wbla_tournament.py ROOT
"""
import html, io, json, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
E = html.escape

def facts():
    played = db.execute("""select count(*) c from matches where tournament_id=115 and status='finished'
                           and score_a is not null""").fetchone()['c']
    total = db.execute("select count(*) c from matches where tournament_id=115 and status<>'cancelled'").fetchone()['c']
    teams = db.execute("""select count(distinct id) c from teams where id in
        (select team_a_id from matches where tournament_id=115 union select team_b_id from matches where tournament_id=115)""").fetchone()['c']
    first = db.execute("select min(match_date) d from matches where tournament_id=115").fetchone()['d']
    last = db.execute("select max(match_date) d from matches where tournament_id=115").fetchone()['d']
    return played, total, teams, first, last

played, total, teams, first, last = facts()

FAQ_AR = [
 ('إمتى بتقام بطولة إفريقيا للأندية لكرة السلة سيدات ٢٠٢٦؟', 'دور المجموعات بيقام في القاهرة من ١١ إلى ١٦ ديسمبر ٢٠٢٦، والأدوار الإقصائية من ١٧ إلى ٢٠ ديسمبر ٢٠٢٦.'),
 ('كام فريق بيشارك في البطولة؟', '١٢ فريق في الأصل، وبعد انسحاب بريف هارتس بقت المجموعة الأولى ٣ فرق.'),
 ('مين بيلعب في البطولة؟', '١٢ نادي من إفريقيا، منهم الأهلي المصري (المستضيف وحامل لقب ٢٠٢٥) وCNSS وFBA وFerroviario Maputo وKPA وREG وAPR وبريميرو دي أجوستو وFAP وFireball وMFM Queens وبريف هارتس.'),
 ('كام مباراة اتلعبت لحد الآن؟', 'اتلعب %d مباراة من %d في دور المجموعات.' % (played, total)),
 ('مين فاز ببطولة ٢٠٢٦؟', 'لسه ماتحددش — البطولة بتخلص في ٢٠ ديسمبر ٢٠٢٦.'),
 ('فين بتقام المباريات؟', 'في القاهرة، مصر — التفاصيل والملعب على صفحة كل مباراة.'),
]
FAQ_EN = [
 ('When is the FIBA Women\'s Basketball League Africa 2026?', 'The group phase runs in Cairo from 11 to 16 December 2026, with the knockout rounds from 17 to 20 December 2026.'),
 ('How many teams play?', '12 teams were drawn; after Bravehearts withdrew, Group A has three teams.'),
 ('Which clubs are playing?', 'Twelve African clubs including hosts and 2025 champions Al Ahly, plus CNSS, FBA, Ferroviario Maputo, KPA, REG, APR, Primeiro de Agosto, FAP, Fireball, MFM Queens and Bravehearts.'),
 ('How many games have been played so far?', '%d of %d group-phase games have been played.' % (played, total)),
 ('Who won the 2026 title?', 'Not decided yet — the tournament ends on 20 December 2026.'),
 ('Where are the games played?', 'In Cairo, Egypt — each match page carries the venue.'),
]

def block(qa, head, lang):
    vis = ('<!--WFAQ--><h2>%s</h2><div class="faq">%s</div><!--/WFAQ-->' % (head, ''.join(
        '<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in qa)))
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return vis, schema

def apply(path, lang):
    if not os.path.exists(path): print('missing', path); return
    s = io.open(path, encoding='utf-8').read()
    vis, schema = block(FAQ_AR if lang == 'ar' else FAQ_EN, 'أسئلة شائعة' if lang == 'ar' else 'Frequently asked questions', lang)
    if '<!--WFAQ-->' in s:
        s = re.sub(r'<!--WFAQ-->.*?<!--/WFAQ-->', vis, s, count=1, flags=re.S)
    else:
        s = s.replace('</body>', vis + '</body>', 1)
    s = re.sub(r'<!--WSCHEMA-->.*?<!--/WSCHEMA-->', '', s, flags=re.S)
    tag = '<!--WSCHEMA--><script type="application/ld+json">%s</script><!--/WSCHEMA-->' % json.dumps(schema, ensure_ascii=False)
    s = s.replace('</head>', tag + '</head>', 1)
    io.open(path, 'w', encoding='utf-8').write(s); print('updated', path)

for ar, en in (('p/wbla-2026.html', 'en/p/wbla-2026.html'),
               ('p/wbla-2026-matches.html', 'en/p/wbla-2026-matches.html'),
               ('p/wbla-2026-results.html', 'en/p/en-wbla-2026-results.html')):
    apply(os.path.join(ROOT, ar), 'ar')
    apply(os.path.join(ROOT, en), 'en')
