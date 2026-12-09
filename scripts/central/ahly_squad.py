#!/usr/bin/env python3
"""Al Ahly club page: squad block from the DB rosters + SEO title/description/H1.

Source of the squad rows: rosters joined to players (BAL 2026, team 333).
Under-18 rule: a player is skipped unless a birth year is known and age >= 18.
Idempotent: the block is replaced between <!--SQD--> and <!--/SQD-->.
"""
import re
import sqlite3

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
TEAM = 333
SEASON = 2026

TITLE_AR = '\u0627\u0644\u0623\u0647\u0644\u064a \u0643\u0631\u0629 \u0633\u0644\u0629: \u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u0641\u0631\u064a\u0642 \u0648\u0627\u0644\u0644\u0627\u0639\u0628\u064a\u0646 \u0648\u0627\u0644\u0645\u0628\u0627\u0631\u064a\u0627\u062a \u0648\u0627\u0644\u0623\u0644\u0642\u0627\u0628 | Egy Basketball'
DESC_AR = ('\u0627\u0644\u0623\u0647\u0644\u064a \u0643\u0631\u0629 \u0633\u0644\u0629: \u0642\u0627\u0626\u0645\u0629 \u0644\u0627\u0639\u0628\u064a \u0627\u0644\u0623\u0647\u0644\u064a \u0644\u0643\u0631\u0629 \u0627\u0644\u0633\u0644\u0629 '
           '\u0628\u0627\u0644\u0645\u0631\u0627\u0643\u0632 \u0648\u0633\u0646\u0629 \u0627\u0644\u0645\u064a\u0644\u0627\u062f\u060c \u0645\u0628\u0627\u0631\u064a\u0627\u062a \u0627\u0644\u0623\u0647\u0644\u064a \u0648\u0646\u062a\u0627\u0626\u062c\u0647\u060c '
           '\u0648\u0623\u0644\u0642\u0627\u0628 \u0627\u0644\u0646\u0627\u062f\u064a \u0641\u064a \u062f\u0648\u0631\u064a \u0627\u0644\u0633\u0644\u0629 \u0627\u0644\u0645\u0635\u0631\u064a \u0648\u0623\u0641\u0631\u064a\u0642\u064a\u0627.')
H1_AR = '\u0627\u0644\u0623\u0647\u0644\u064a \u0643\u0631\u0629 \u0633\u0644\u0629'

HEAD = ('<div class="nw" id="squad"><h2>\u0642\u0627\u0626\u0645\u0629 \u0641\u0631\u064a\u0642 \u0627\u0644\u0623\u0647\u0644\u064a \u0644\u0643\u0631\u0629 \u0627\u0644\u0633\u0644\u0629</h2>'
        '<p>\u0642\u0627\u0626\u0645\u0629 \u0631\u062c\u0627\u0644 \u0627\u0644\u0623\u0647\u0644\u064a \u0641\u064a \u0628\u0637\u0648\u0644\u0629 \u0625\u0641\u0631\u064a\u0642\u064a\u0627 \u0644\u0644\u0623\u0646\u062f\u064a\u0629 (BAL 2026)\u060c '
        '\u0645\u0646 \u0627\u0644\u0631\u0648\u0633\u062a\u0631 \u0627\u0644\u0631\u0633\u0645\u064a \u0644\u0644\u0628\u0637\u0648\u0644\u0629. '
        '\u0627\u0644\u0623\u0639\u0645\u0627\u0631 \u0645\u062d\u0633\u0648\u0628\u0629 \u0645\u0646 \u0633\u0646\u0629 \u0627\u0644\u0645\u064a\u0644\u0627\u062f\u060c \u0648\u0623\u064a \u0644\u0627\u0639\u0628 \u062a\u062d\u062a \u0661\u0668 \u0633\u0646\u0629 \u0645\u0634 \u0628\u064a\u062a\u0646\u0634\u0631.</p>'
        '<div class="tw"><table class="vn"><tr><th>#</th><th>\u0627\u0644\u0645\u0631\u0643\u0632</th><th>\u0627\u0644\u0644\u0627\u0639\u0628</th><th>\u0633\u0646\u0629 \u0627\u0644\u0645\u064a\u0644\u0627\u062f</th></tr>')
TAIL = ('</table></div><p><a href="t-al-ahly.html">\u0646\u062a\u0627\u0626\u062c \u0648\u062a\u0631\u062a\u064a\u0628 \u0641\u0631\u064a\u0642 \u0627\u0644\u0623\u0647\u0644\u064a</a>'
        ' \u00b7 <a href="wbla-2026.html">\u0628\u0637\u0648\u0644\u0629 \u0623\u0641\u0631\u064a\u0642\u064a\u0627 \u0644\u0644\u0623\u0646\u062f\u064a\u0629 2026</a></p></div>')

POS_AR = {'PG': '\u0645\u0633\u062a\u0637\u064a\u0644 \u0623\u0648\u0644', 'SG': '\u0645\u0633\u062a\u0637\u064a\u0644 \u062b\u0627\u0646\u064a',
          'SF': '\u062c\u0646\u0627\u062d', 'PF': '\u062c\u0646\u0627\u062d \u0642\u0648\u064a', 'C': '\u0633\u0646\u062a\u0631', 'F': '\u062c\u0646\u0627\u062d'}

db = sqlite3.connect(DB)
rows = db.execute('''select r.jersey_number, r.position, p.full_name_ar, p.full_name_en, p.birth_year
                     from rosters r join players p on p.id = r.player_id
                     where r.team_id = ? order by r.jersey_number''', (TEAM,)).fetchall()
print('roster rows', len(rows))
body = []
skipped = 0
for jersey, pos, ar, en, by in rows:
    if not by or SEASON - int(by) < 18:
        skipped += 1
        continue
    name = ar or en
    if en and ar:
        name = '%s <span dir="ltr">(%s)</span>' % (ar, en)
    body.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                % (jersey if jersey is not None else '', POS_AR.get((pos or '').upper(), pos or ''), name, by))
print('published rows', len(body), 'skipped (under 18 or no birth year)', skipped)

block = '<!--SQD-->' + HEAD + ''.join(body) + TAIL + '<!--/SQD-->'

p = ROOT + '/p/club-al-ahly-club.html'
h = open(p, encoding='utf8').read()
if '<!--SQD-->' in h:
    h = re.sub(r'<!--SQD-->.*?<!--/SQD-->', block, h, flags=re.S)
    where = 'replaced'
else:
    anchor = h.find('<!--WBLA-->')
    if anchor < 0:
        anchor = h.find("<div class='post-footer")
    h = h[:anchor] + block + h[anchor:]
    where = 'inserted'
open(p, 'w', encoding='utf8').write(h)
print('squad block', where)

# SEO: title, description, H1 for this page only
h = open(p, encoding='utf8').read()
h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE_AR, h, count=1, flags=re.S)
h = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + DESC_AR + r'\g<2>', h, count=1)
h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + TITLE_AR + r'\g<2>', h, count=1)
h = re.sub(r'(<h1[^>]*>).*?(</h1>)', r'\g<1>' + H1_AR + r'\g<2>', h, count=1, flags=re.S)
open(p, 'w', encoding='utf8').write(h)
print('title/desc/h1 updated')
