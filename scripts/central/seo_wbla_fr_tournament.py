# -*- coding: utf-8 -*-
"""French FAQ + FAQPage schema on the WBLA tournament pages. Idempotent: <!--WFAQ--> / <!--WSCHEMA-->."""
import html, io, json, os, re, sqlite3, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
E = html.escape
played = db.execute("select count(*) c from matches where tournament_id=115 and status='finished' and score_a is not null").fetchone()['c']
total = db.execute("select count(*) c from matches where tournament_id=115 and status<>'cancelled'").fetchone()['c']
QA = [
 ("Quand se déroule la FIBA Women's Basketball League Africa 2026 ?",
  "La phase de groupes se joue au Caire du 11 au 16 décembre 2026, et les phases finales du 17 au 20 décembre 2026."),
 ("Combien d'équipes participent ?", "12 équipes étaient engagées ; après le retrait de Bravehearts, le groupe A compte trois équipes."),
 ("Quels clubs jouent le tournoi ?",
  "Douze clubs africains, dont Al Ahly (hôte et champion 2025), CNSS, FBA, Ferroviario Maputo, KPA, REG, APR, Primeiro de Agosto, FAP, Fireball, MFM Queens et Bravehearts."),
 ("Combien de matchs ont déjà été joués ?", "%d matchs de la phase de groupes sur %d ont été joués." % (played, total)),
 ("Qui a gagné l'édition 2026 ?", "Pas encore décidé : le tournoi se termine le 20 décembre 2026."),
 ("Où se jouent les matchs ?", "Au Caire, en Égypte ; le lieu exact figure sur la page de chaque match."),
]
vis = '<!--WFAQ--><h2>Questions fréquentes</h2><div class="faq">%s</div><!--/WFAQ-->' % ''.join(
    '<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in QA)
schema = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in QA]}
CSS = """<style data-seopage='1'>
div.faq{margin:8px 0 14px}
div.faq details{background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;margin:6px 0}
div.faq summary{font-weight:700;color:#1B2A41;cursor:pointer;line-height:1.9}
div.faq details[open] summary{color:#E8590C}
div.faq details p{margin:6px 0 2px;line-height:1.9;color:#1B2A41}
</style>"""
for f in ('fr/p/wbla-2026.html', 'fr/p/wbla-2026-resultats.html'):
    p = os.path.join(ROOT, f)
    if not os.path.exists(p): print('missing', f); continue
    s = io.open(p, encoding='utf-8').read()
    if '<!--WFAQ-->' in s:
        s = re.sub(r'<!--WFAQ-->.*?<!--/WFAQ-->', lambda m: vis, s, count=1, flags=re.S)
    else:
        anchor = s.find('<style data-socftr')
        if anchor < 0: anchor = s.find('<footer')
        s = (s[:anchor] + vis + s[anchor:]) if anchor > 0 else s.replace('</body>', vis + '</body>', 1)
    s = re.sub(r'<!--WSCHEMA-->.*?<!--/WSCHEMA-->', '', s, flags=re.S)
    s = s.replace('</head>', '<!--WSCHEMA--><script type="application/ld+json">%s</script><!--/WSCHEMA-->' % json.dumps(schema, ensure_ascii=False), 1)
    if "data-seopage='1'" not in s: s = s.replace('</head>', CSS + '</head>', 1)
    io.open(p, 'w', encoding='utf-8').write(s); print('updated', f)
