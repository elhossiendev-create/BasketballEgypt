# -*- coding: utf-8 -*-
import re, urllib.parse

base = open('/tmp/gm/en/p/en-16days-day-15.html', encoding='utf-8').read()

old_short = "Integrity and transparency in basketball: the foundation of success, sustainability, and protection for everyone"
new_short = "Human Rights Day: closing the dossier and the start of the commitment"
old_desc = "The strength of a sport is not measured only by the championships it wins, but by its ability to build a system that succeeds and lasts: one that gives everyone a fair chance to take part and to grow, and that keeps players, families, and fans confident in the institutions and in the people who run them."
new_desc = "The campaign ends today, but the commitment does not: safe courts, equal chances, and rights kept for every player, every day of the year."

h = base
h = h.replace(old_short, new_short)
h = h.replace(old_desc, new_desc)
h = h.replace('09 December 2026', '10 December 2026')
h = h.replace('09 December ·', '10 December ·')
h = h.replace('en-16days-day-15.html', 'en-16days-day-16.html')
h = h.replace('p/16days-day-15.html', 'p/16days-day-16.html')
q_old = urllib.parse.quote(old_short)
q_new = urllib.parse.quote(new_short)
h = h.replace(q_old, q_new)
h = h.replace('Day 15 of 16', 'Day 16 of 16')

article = '''<nav class="crumbs" aria-label="Breadcrumb" style="font-size:14px;color:#8A6A4F;margin-bottom:6px"><a href="https://egybasketball.com/en/" style="color:var(--or);text-decoration:none">Home</a> / <a href="https://egybasketball.com/en/p/en-16-days-activism.html" style="color:var(--or);text-decoration:none">16 Days of Activism</a> / <a href="https://egybasketball.com/en/p/en-16days-day-16.html" style="color:var(--or);text-decoration:none">Day 16</a></nav>
<span class="badge">Article of the day · Day 16 of 16</span>
<h1 style="font-size:24px">Human Rights Day: closing the dossier and the start of the commitment</h1>
<div class="meta">10 December · Axis: Sport is a right for everyone · Published: 10 December 2026 · <a href="en-16-days-activism.html" style="color:var(--or)">Full dossier</a></div>
<p class="lead" style="font-size:18px;font-weight:600;color:#7A3A08">The campaign ends today, but the commitment does not: safe courts, equal chances, and rights kept for every player, every day of the year.</p>
<p>On 10 December the world marks Human Rights Day, and the 16 Days campaign comes to a close. This close is not the end of a story; it fixes a principle: the rights we have talked about across this dossier — the right to play, safety, equality, and freedom from discrimination — are not a seasonal subject. They are the everyday basis of any healthy sports environment.</p>
<h2>What did this dossier carry?</h2>
<p>Across sixteen articles we moved between four axes: sport is a right for everyone, safe courts, women in sports leadership, and shared responsibility. We tied every article to real content from our own courts: girls' and women's competitions that are actually played, teams competing, referees and coaches leading, and complaint numbers available to anyone who needs them.</p>
<h2>What stays after the campaign?</h2>
<ul>
<li><b>The fixed reference:</b> the 2025 Code of Conduct for the protection of women and girl players stays in the Safe Sport section of the site, a reference for clubs, families, and coaches.</li>
<li><b>The coverage:</b> our coverage of women's and girls' competitions continues on the same standards.</li>
<li><b>The open invitation:</b> every club that has not yet adopted written protection rules should start today; the templates are available and the effect is certain.</li>
</ul>
<p>Thank you to everyone who followed the dossier and shared it. Safe courts are not built by campaigns alone; they are built every day by a coach who is aware, a family that follows up, a club that takes it seriously, and a player who knows her rights.</p>
<div class="linkbox" style="background:#FFF4E8;border:1.5px solid #E8590C;border-radius:14px;padding:14px 16px;margin:22px 0"><b>From the site's content:</b>
<ul style="margin:8px 0 0 22px">
<li><a href="https://egybasketball.com/en/p/en-16-days-activism.html" style="color:#1B2A41;font-weight:700">The full campaign dossier</a></li>
<li><a href="https://egybasketball.com/en/p/en-safety.html" style="color:#1B2A41;font-weight:700">Safe Sport and young player safety</a></li>
<li><a href="https://egybasketball.com/p/s-alexandria-first-women.html" style="color:#1B2A41;font-weight:700">Alexandria women's First Division league</a></li>
</ul></div>
<div class="refbox" style="background:#FFF4E8;border-radius:12px;padding:14px 16px;margin:22px 0">
<b>The fixed reference for this dossier:</b> the 2025 Code of Conduct for the protection of women and girl players on our site —
<a href="https://egybasketball.com/p/safety-girls-code-en.html" style="color:#E8590C;font-weight:700">English</a> ·
<a href="https://egybasketball.com/p/safety-girls-code.html" style="color:#E8590C;font-weight:700">Arabic</a></div>
<div class="pn"><a href="en-16days-day-15.html">→ Day 15: Integrity and transparency in the game</a><a href="en-16-days-activism.html">Back to the full dossier ←</a></div>
<div class="byline">Prepared by: Elhossien Mohamed<br>Part of the "16 Days of Activism" dossier – Egy Basketball</div>
<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">Contact: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></div>
'''

i = h.find('<nav class="crumbs"')
j = h.find('<!--SHR-->')
assert i > 0 and j > i
h = h[:i] + article + h[j:]

open('/tmp/gm/en/p/en-16days-day-16.html', 'w', encoding='utf-8').write(h)
print('written', len(h))
print('leftover day-15 url refs:', h.count('en-16days-day-15.html'), '(1 = prev link, expected)')
print('title:', re.search(r'<title>(.*?)</title>', h, re.S).group(1)[:120])
print('canonical:', re.search(r'rel="canonical" href="([^"]+)"', h).group(1))
