#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English edition of the 16 Days dossier: hub + one article per campaign day.
Mirrors the Arabic generator (/tmp/central/days16_gen.py) with the same layout,
images, hreflang and byline. Usage: days16_en.py ROOT [N]  (N = days published)
Output: ROOT/en/p/en-16-days-activism.html and ROOT/en/p/en-16days-day-NN.html
Content rules: no player or club names, no claims about the federation,
byline "Prepared by: Elhossien Mohamed", no invented statistics."""
import html, os, sys, datetime, json

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TODAY = datetime.date.today()


def auto_n():
    if TODAY < datetime.date(2026, 12, 3):
        return 9
    return min(16, 9 + (TODAY - datetime.date(2026, 12, 3)).days)


N = int(sys.argv[2]) if len(sys.argv) > 2 else auto_n()
N = max(1, min(16, N))

SITE = 'https://egybasketball.com'
HUB_AR = '16-days-activism'
HUB_EN = 'en-16-days-activism'

# pull CSS + helpers from the Arabic generator (definitions only, nothing is built)
_g = {'__name__': 'ar_gen', '__file__': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'days16_gen.py')}
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'days16_gen.py'), encoding='utf8').read()
exec(_src[:_src.index('# ---------------- hub')], _g)
CSS = _g['CSS']

CAMPAIGN_START = datetime.date(2026, 11, 25)
PUB = {n: (datetime.date(2026, 12, 3) if n <= 9 else datetime.date(2026, 12, 3) + datetime.timedelta(days=n - 9))
       for n in range(1, 17)}


def camp_date(n):
    return CAMPAIGN_START + datetime.timedelta(days=n - 1)


def fmt(d):
    return d.strftime('%d %B')


def ar_slug(n):
    return '16days-day-%02d' % n


def slug(n):
    return 'en-16days-day-%02d' % n


AXES = ['Sport is a right for everyone',
        'Safe arenas',
        'Women in sports leadership',
        'Collective responsibility']

SAFETY_BTNS = ('''<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px">
<a href="https://egybasketball.com/p/safety-girls-code-en.html" style="background:#FFF4E8;color:#1B2A41;border-radius:12px;padding:10px 20px;font-weight:800;text-decoration:none">Code of Conduct 2025 (English)</a>
<a href="https://egybasketball.com/p/safety-girls-code.html" hreflang="ar" style="background:transparent;color:#fff;border:2px solid #FFF4E8;border-radius:12px;padding:10px 20px;font-weight:800;text-decoration:none">مدونة السلوك 2025 - عربي</a>
</div>''')

REFBOX = ('''<div style="background:#FFF4E8;border-right:4px solid #E8590C;border-radius:12px;padding:14px 16px;margin:22px 0">
<b>The fixed reference for this dossier:</b> the 2025 Code of Conduct for the protection of women and girl players on our site —
<a href="''' + SITE + '''/p/safety-girls-code-en.html" style="color:#E8590C;font-weight:700">English</a> ·
<a href="''' + SITE + '''/p/safety-girls-code.html" style="color:#E8590C;font-weight:700">Arabic</a></div>''')

DAYS = {
 1: ('Sport stands against violence: why this dossier exists',
     'Sport is a place that should be safe for every girl who plays. This dossier follows the global 16 Days of Activism campaign, day by day, from inside Egyptian basketball.',
     '''<p>The global 16 Days of Activism against Gender-Based Violence begins on 25 November, the International Day for the Elimination of Violence against Women, and ends on 10 December, Human Rights Day. The idea is simple: sixteen days of sustained awareness to remind everyone that violence against women and girls is a concern for the whole of society, not for women alone.</p>
<p>Sport has a natural place in that campaign. A court is supposed to be a safe space: a girl goes to training to learn, compete and grow, not to hear a hurtful comment or face a situation that frightens her. When the environment is safe, players stay in the game and the level of the sport rises. When it is not, we lose whole generations of talent in silence.</p>
<h2>Why a dossier rather than separate articles?</h2>
<p>We chose not to publish isolated pieces that are read and forgotten, but a connected series across the sixteen days. Each day is tied to one axis of protection, and each article is linked to real content on our site: matches, tournaments and girls' and women's teams that actually play, and news of referees and coaches who actually run those games. Awareness here is not general talk; it is tied to our own courts and competitions.</p>
<h2>Four axes</h2>
<ul>
<li><b>Sport is a right for everyone:</b> every girl's right to play and compete without discrimination.</li>
<li><b>Safe arenas:</b> confronting harassment, bullying and abuse in all their forms.</li>
<li><b>Women in sports leadership:</b> backing women coaches, referees and administrators.</li>
<li><b>Collective responsibility:</b> the role of clubs, families, fans and the media.</li>
</ul>
<p>At the end of every article we return to the fixed reference: the 2025 Code of Conduct for the protection of women and girl players, with its binding rules and complaint channels, so that the rules stay present rather than becoming a slogan.</p>'''),

 2: ('A girl\'s right to play: an equal chance, not a favour',
     'Sport is a right, not a privilege. Every girl should find a team that welcomes her, a coach who teaches her and a competition where she can play, without discrimination.',
     '''<p>On the second day of the campaign we start from the foundation: the right to play. When a girl decides to take up basketball she is not asking for a favour; she is exercising a right to sport, movement and competition, exactly like any other player.</p>
<p>Equal opportunity means practical things: a training hall that is available, qualified coaching, and an organised competition where teams play real matches with documented schedules and results. Anyone who follows girls' competitions on our site sees that activity every day: under-14, under-16 and under-18 tournaments across Cairo, Giza, Alexandria, Port Said, Dakahlia and other regions, with dozens of teams and hundreds of players.</p>
<h2>What does non-discrimination mean in practice?</h2>
<ul>
<li>No girl is turned away because of how she looks, how she speaks, where she lives or her social background.</li>
<li>Girls' and women's teams get the same seriousness in organisation and follow-up.</li>
<li>A player is allowed to make mistakes, learn and grow in the game without mockery.</li>
</ul>
<p>Every girls' match that is played and documented is a step in that direction. That is why we cover girls' and women's competitions with the same care: schedules, results and standings, because documentation is itself a message: these competitions are real, and these players exist and compete on merit.</p>'''),

 3: ('Women referees and coaches: a presence worth backing',
     'In running matches, coaching teams and leading competitions, women play a central role that deserves recognition and sustained support.',
     '''<p>Basketball does not rest on players alone. Behind every organised match there is a refereeing crew, behind every team a coaching staff, and behind every competition administrators who arrange schedules and halls. When women take on these roles, as referees, coaches or administrators, they add a leadership model that young girls need to see in front of them.</p>
<h2>Refereeing is responsibility and trust</h2>
<p>A refereeing crew carries responsibility for the fairness of the match and its atmosphere. A good referee does not only manage the score; they set the rhythm of the court and stop infringements before they escalate. Our coverage of refereeing crews in the Murtabit League finals, men's and women's, comes from that idea: refereeing is a profession that deserves documentation and respect.</p>
<h2>Women coaches as a model</h2>
<p>The presence of women coaches in girls' and women's team staff has an effect beyond tactics: a young player who sees a woman leading a team understands that her place in the game does not end when she stops playing. Supporting women in sports leadership means opening qualification and coaching pathways to them, and celebrating their work in the same space as their colleagues'.</p>
<p>We call on clubs to highlight their women's cadres in coaching, refereeing and administration, and to open opportunities for them to develop. The game gains from every competent person who finds their place.</p>'''),

 4: ('Bullying and verbal abuse in the arena: when competition stops being safe',
     'Strong competition is part of sport. Bullying, mockery and verbal abuse have no place in it, from the stands or from inside the teams.',
     '''<p>Every match has a winner and a loser; that is the nature of the game. But there is a line that must not be crossed: competition turning into mockery of a player, comments about her appearance, whispers and laughter aimed at embarrassing her, or verbal abuse from the stands or from inside the court.</p>
<h2>What does bullying look like in sport?</h2>
<ul>
<li>Mocking comments about performance, appearance or weight.</li>
<li>Humiliating nicknames that stick to a player among her teammates.</li>
<li>Deliberate exclusion from passing or from taking part in training.</li>
<li>Abusive messages or posts on social media after matches.</li>
</ul>
<p>The impact of bullying is not measured by the laughter it produces in others but by what it does to the person who receives it: many girls leave sport not because they stopped loving it, but because the environment became harmful. Every player who leaves for that reason is a loss to the whole game.</p>
<h2>What can be done?</h2>
<p>It starts with the coach and the club administration: clear rules inside the team, immediate intervention at any transgression, and a culture that makes mockery unacceptable rather than "just a joke". Families have a role too: noticing a change in how a daughter feels about training, talking with her, and contacting the club when needed. The bullying and abuse section on our site explains the signs and the right steps, one by one.</p>'''),

 5: ('The coach is responsible for building a safe environment',
     'A coach is not only a teacher of skills; they are the first person responsible for the atmosphere of training: respect for players, no abuse of power, and no psychological violence.',
     '''<p>Training is where a player spends most of her time in sport, and it is where the relationship with the coach shapes everything: how she learns, how she handles mistakes, and whether she feels safe enough to try again.</p>
<h2>Authority and its limits</h2>
<p>A coach holds real power over a player's progress, playing time and confidence. That power is a trust, not a licence. Shouting that humiliates, punishment that frightens, comments about a player's body, or pressure to train while injured are all forms of harm, whatever the intention behind them.</p>
<h2>Practical principles for a safe training environment</h2>
<ul>
<li>Clear, published rules for conduct inside the team, applied to everyone equally.</li>
<li>Feedback that criticises the performance, never the person.</li>
<li>No one-to-one closed-door sessions with minors; training and meetings stay visible and open.</li>
<li>Respect for rest, injury and the player's own limits.</li>
<li>A clear, known route for a player or parent to raise a complaint.</li>
</ul>
<p>Coaches who build this environment are not softer; they get better results, because players stay longer, trust more and perform with less fear. Our guidance pages for families and coaches explain the practical steps, and the 2025 Code of Conduct sets out the binding rules in full.</p>'''),

 6: ('Violence should never be the price of staying in sport',
     'Many leave the game not because of a lack of ability but because of abuse and discrimination. Staying in sport is a right, not a reward for putting up with harm.',
     '''<p>There is a sentence that appears again and again when players explain why they stopped: "I loved the game, but I could not take the environment any more." It is not a question of talent. It is a question of what a girl is asked to endure in order to keep playing.</p>
<h2>The hidden cost of endurance</h2>
<p>When a player is told that abuse is part of the price of success, that she must be "strong enough" to absorb humiliation, or that complaining will end her career, the sport is quietly selecting for silence rather than for ability. The players who stay are not necessarily the best; they are the ones who could bear the most.</p>
<h2>A different message</h2>
<ul>
<li>No player owes anyone her tolerance of harm in exchange for a place on a team.</li>
<li>Leaving an abusive environment is not weakness, and reporting it is not betrayal of the team.</li>
<li>Clubs and coaches who protect players keep more of them in the game, for longer.</li>
</ul>
<p>Documenting women's and girls' competitions matters here too: when a player can see a full season, standings, results and a future in the competition, staying in sport becomes a realistic path rather than a gamble. That is one reason we cover women's leagues with the same detail as any other competition on the site.</p>'''),

 7: ('Sport builds confidence and independence',
     'Basketball does not only teach shooting; it builds character, self-confidence and a sense of team. Those gains stay with a player for life.',
     '''<p>Ask any player what the game gave her and the answer rarely starts with tactics. It starts with confidence: the experience of being trusted with the ball, of failing and trying again, of belonging to a group that depends on her.</p>
<h2>What the court teaches</h2>
<ul>
<li><b>Decision-making:</b> a player learns to read a situation and act under pressure.</li>
<li><b>Resilience:</b> losing a match becomes information, not a verdict on her worth.</li>
<li><b>Belonging:</b> a team is a place where a girl is expected, needed and accountable.</li>
<li><b>Independence:</b> training routines, travel, discipline and time management build habits that outlast a career.</li>
</ul>
<p>These gains are especially important for girls growing up in environments that narrow their space. A court can be one of the few places where a girl is judged on what she does rather than on expectations attached to her gender.</p>
<p>That is why access matters: a girl who never gets a team, a coach or a competition never gets these gains either. Covering girls' competitions in detail, region by region and age group by age group, is part of keeping that door open.</p>'''),

 8: ('Safe, inclusive sport for girls with disabilities',
     'Inclusion for all means all: safe and inclusive sport for girls with disabilities, without discrimination or exclusion.',
     '''<p>When we say sport is a right for everyone, the real test of that sentence is persons with disabilities of every kind: physical, sensory, intellectual and psychosocial. Do they find a way onto the court? Do facilities and clubs consider them when they plan their activities?</p>
<h2>What inclusive sport means</h2>
<ul>
<li>Sporting activities available to girls with disabilities of all kinds, designed around their abilities and needs.</li>
<li>Accessible facilities: entrances, corridors and halls that can be reached and used safely.</li>
<li>Coaches qualified to work with different abilities, and a team culture that welcomes everyone.</li>
<li>No mockery and no exclusion: disability is a reason to design the environment properly, not a reason for pity or dismissal.</li>
</ul>
<p>Protection here is twofold: girls with disabilities are more exposed to bullying and abuse, so the rules of a safe environment matter even more: watching the atmosphere of training, clear reporting channels, and educating teams on full respect.</p>
<p>We call on clubs and academies to open their activities to everyone, and to work with specialised bodies in Paralympic sport and inclusive sport to design suitable programmes. A court that fits everyone is a stronger court.</p>'''),

 9: ('International Day of Persons with Disabilities: rights first, and girls at the heart of it',
     'On 3 December, the International Day of Persons with Disabilities, we affirm the rights of persons with disabilities of every kind, and place women and girls with disabilities at the heart of the 16 Days campaign.',
     '''<p>The world marks the International Day of Persons with Disabilities on 3 December, a day designated by the United Nations to recall the rights of persons with disabilities and the need for their full participation in education, health, work, sport and public life.</p>
<h2>Rights of every kind</h2>
<p>When we speak of disability we are speaking of several kinds at once: physical, sensory (visual or hearing), intellectual and psychosocial. Each has its own requirements for accessibility and support, and each person holds the same right to play, compete and take part in decisions.</p>
<ul>
<li>Disability is not a deficiency in the person; it is a barrier in the environment when that environment is not prepared to receive them.</li>
<li>Accessibility is a right: entrances, corridors, halls, information and accessible means of communication.</li>
<li>Inclusion is not charity or care; it is respect for the person's abilities and decisions.</li>
<li>Protection from abuse matters most for those most exposed to exclusion.</li>
</ul>
<h2>And why women and girls in particular?</h2>
<p>Within the 16 Days campaign against gender-based violence, women and girls with disabilities hold a particular place: they face barriers linked to disability and barriers linked to gender at the same time, with fewer sporting opportunities, greater difficulty reaching facilities, and a social gaze that treats them as objects of care rather than as athletes with judgement and ability.</p>
<p>So the message here is double and clear: the rights of persons with disabilities of every kind, and the right of women and girls with disabilities to safe, accessible courts where they play sport with dignity.</p>
<h2>What clubs can do in practice</h2>
<ul>
<li>Review the real accessibility of the facility: entrances, corridors, toilets, stands.</li>
<li>Run inclusive sport programmes with specialists in Paralympic and inclusive sport.</li>
<li>Train coaching and administrative staff to support different abilities.</li>
<li>Provide clear reporting channels for abuse or bullying, with stronger protection for girls with disabilities.</li>
<li>Showcase athletes with disabilities in the media; a visible model changes culture faster than words.</li>
</ul>
<p>The fixed reference for this dossier is the 2025 Code of Conduct for the protection of women and girl players, with its binding rules and complaint channels.</p>'''),
 10: ('Families and fans: cheering without abuse',
     'The stands are part of the sporting environment. Families who support with sense and fans who cheer with respect create an atmosphere worthy of the game and of our girls.',
     '''<p>In girls\' age-group matches in particular, the stand sits close to the court and every word reaches the players. Enthusiastic support lifts performance; a hurtful remark can shake a young player for a whole game. The responsibility here is collective: families, fans and friends.</p>
<h2>For families: support without pressure</h2>
<ul>
<li>Cheer the effort, not only the result: "you played with focus" helps more than "you have to win".</li>
<li>Do not give technical instructions from the stand; the team has one coach.</li>
<li>Follow the training atmosphere quietly, and ask your daughters about training the way you ask about school.</li>
<li>If something worries you, raise it with the club administration through the official channels.</li>
</ul>
<h2>For fans: respect without exception</h2>
<p>Cheering is a right; abuse is not part of it. Comments on a player\'s body or family, mockery of individual mistakes, or insulting chants aimed at the opposing team are all behaviour that spoils the match and harms girls at a young age. Fair competition means cheering your team loudly and applauding your opponent for a good play.</p>
<p>Clubs are responsible for the atmosphere in their own stands too: organised entry, dealing with excesses, and clear messages before matches that abuse is not allowed. A clean environment is what everyone deserves.</p><h2 id="online-abuse-referees">Online abuse against referees, especially women referees</h2><p>After every big match the crowd writes about the referee. Disagreeing with a call is a legitimate opinion, and its proper route is an official complaint to the federation and a review of the play. Personal abuse of a referee on social media, or mockery of her looks, background, clothing or the fact that she is a woman, is neither opinion nor criticism, and is not acceptable under any label.</p><h2>Why it hurts the game</h2><ul><li>A woman referee who is attacked after a match may think about quitting before the next one, and her decisions come under pressure. The game ends up losing women referees and coaches.</li><li>There are few women referees to begin with. Every attack pushes girls who consider refereeing out of the picture and leaves them without a role model.</li><li>Young players read the comments too, and learn from them how society treats a woman in a decision-making role.</li></ul><h2>An incident after a deciding match</h2><p>After the deciding match of the men's league final, a published report said that strong objections appeared on social media to some decisions of the officiating crew, aimed specifically at one international woman referee, who was the first Egyptian, Arab and African woman to officiate basketball at the Olympics (Tokyo 2020). (<a href="https://www.eremnews.com/sports/gr24n19" rel="noopener" target="_blank">Source: Eremnews, in Arabic</a>)</p><p>The site's editors observed for themselves comments that went beyond objecting to decisions and became personal abuse after the match. This is first-hand testimony. We could not find published documentation of the details, so we quote none of it and describe only the type: comments that attack the person, not the decision.</p><p>According to what the site's editors saw, the abuse came from the fans of one of the two big clubs. The published report concerns objections to decisions. We name no club in this dossier until published documentation is available.</p><p><b>Note:</b> this site is not an authority on refereeing and does not judge the officiating decisions. We speak about the principle only: protecting referees from abuse.</p><h2>Who is responsible</h2><ul><li><b>Clubs:</b> a clear statement against abuse after every match, no official accounts that incite, and action against affiliated players and staff who cross the line.</li><li><b>Fans:</b> object to decisions through official channels, do not share or repost abusive posts, and report abusive comments.</li><li><b>The federation:</b> a clear channel for club complaints about officiating, and published procedures against abuse of officials.</li><li><b>Media:</b> cover the objection to the decision without amplifying or reposting the abuse.</li></ul><p>The match ends, and the referee who officiated it stays one of us. Standing up for her after abuse is not defending a decision. It defends the right of every girl to enter this field without being attacked.</p>
<h2>What good looks like on match day</h2>
<ul>
<li>Supporters keep comments about performance, not about people.</li>
<li>Coaches and administrators intervene early when a stand crosses the line.</li>
<li>Girls know who to turn to inside the club if a comment frightens or embarrasses them.</li>
<li>Everyone remembers the match is for the players, not for the adults around it.</li>
</ul>
<p>The fixed reference for this dossier is the 2025 Code of Conduct for the protection of women and girl players, with its binding rules and complaint channels.</p>'''),
 11: ('Sports media and responsible coverage',
     "The media can open doors for women's basketball or close them. Responsible coverage shows the game, checks the facts and respects the players.",
     '''<p>When the media covers women's basketball seriously - results, reports and pictures from the court - it tells the public, families and young players that this game is worth following. When it ignores the game or reduces it to a footnote, it sends the opposite message. Coverage is a decision, and it has an effect.</p>
<h2>Principles of responsible coverage</h2>
<ul>
<li><b>Accuracy first:</b> results, names and dates come from verified sources before publication.</li>
<li><b>Focus on the game:</b> performance, tactics and talent are the story, nothing else.</li>
<li><b>Respect privacy:</b> no pictures or personal information about young players outside a sporting context.</li>
<li><b>Do not amplify rumours:</b> an unverified report about a problem at a court can wrong individuals and entire teams.</li>
<li><b>A fair share of space:</b> girls' and women's competitions deserve the same care in coverage and follow-up.</li>
</ul>
<p>On this site we hold to these principles in our coverage of women's and girls' competitions: verified results, updated tables, and news built on confirmed information. Every outlet that does the same helps build a safer and fairer environment for players.</p>
<p>The fixed reference for this dossier is the 2025 Code of Conduct for the protection of women and girl players, with its binding rules and complaint channels.</p>'''),
}

# per-article images: (hero, og, alt, caption, max-width, w, h)
ART_IMG = {
 9: ('/img/16days-day09-hero.jpg', '/img/16days-day09-og.jpg',
     'Girls in basketball kit on sports wheelchairs in an indoor hall, one holding the ball and smiling, with the words "the right to play is a right for everyone", the Egy Basketball logo and a reference to the International Day of Persons with Disabilities, 3 December',
     'International Day of Persons with Disabilities · 3 December, the right to play is a right for everyone', '100%', 1200, 800),
 1: ('/img/16days-day01-hero.jpg', '/img/16days-day01-og.jpg',
     'Campaign poster for 16 Days: girls in hijab playing basketball in a lit indoor hall, one holding the ball, with the words "a safe court is every player\'s right" and "16 Days of Activism against Violence against Women, 25 November - 10 December"',
     'A safe court is every player\'s right · 16 Days of Activism against Violence against Women', '560px', 800, 1423),
 3: ('/img/refs-day03-hero.jpg', '/img/refs-day03-og.jpg',
     'Three women basketball referees standing on the court of an indoor hall, one wearing a sports hijab, with the site badge egybasketball.com | Egy Basketball in Arabic',
     'Illustrative image: women referees on court, carrying the egybasketball.com site badge', '100%', 1200, 800, 'Basketball does not rest on players alone'),
}

MATCH_LINKS = {
 1: [('Match page: a women\'s Murtabit League fixture', '/p/m-3610.html')],
 2: [('Match page: under-18 girls', '/p/m-3980.html')],
 3: [('Match page: women\'s Premier B', '/p/m-2899.html')],
 4: [('Match page: women\'s Premier B', '/p/m-2892.html')],
 6: [('Match page: women\'s Premier B', '/p/m-2894.html')],
 7: [('Match page: under-14 girls', '/p/m-3761.html')],
 8: [('Match page: under-18 girls', '/p/m-3978.html')],
}

SITE_LINKS = {
 1: [('The women\'s Murtabit League on the site', '/p/z-ebf-murtabit-r8.html'),
     ('Safe Sport and youth safety section', '/p/safety.html')],
 2: [('Girls\' competitions on the site (U10 to U20)', '/p/c-u14-girls.html'),
     ('Giza: under-16 girls', '/p/z-gz-u16-girls.html')],
 3: [('Refereeing crews coverage', '/p/referees.html'),
     ('Safe Sport and youth safety section', '/p/safety.html')],
 4: [('Bullying and abuse in sport: guidance', '/p/safety-self-protection.html')],
 5: [('Guidance for families and coaches', '/p/safety-youth-players.html'),
     ('Code of Conduct 2025 (English)', '/p/safety-girls-code-en.html')],
 6: [('Women\'s competition results', '/p/c-u20-girls.html')],
 7: [('Under-16 girls standings: Port Said', '/p/z-ps-u16-girls.html')],
 8: [('Safe Sport and youth safety section', '/p/safety-youth-players.html'),
     ('Under-12 girls competitions', '/p/c-u12-girls.html')],
 9: [('The 2025 Code of Conduct for women and girl players', '/p/safety-girls-code-en.html'),
     ('Safe Sport section on the site', '/p/safety.html')],
}


def seo_head(title, desc, canon, jl, img=None, alt_ar=None):
    url = SITE + '/en/p/' + canon + '.html'
    imgurl = (SITE + img) if img else (SITE + '/img/og-default-ar.jpg')
    h = ('<title>' + html.escape(title, quote=False) + '</title>\n'
         '<meta name="description" content="' + html.escape(desc) + '">\n'
         '<link rel="canonical" href="' + url + '">\n'
         '<link rel="alternate" hreflang="en" href="' + url + '">\n'
         '<link rel="alternate" hreflang="ar-EG" href="' + SITE + '/p/' + alt_ar + '.html">\n'
         '<link rel="alternate" hreflang="x-default" href="' + SITE + '/p/' + alt_ar + '.html">\n'
         '<meta name="robots" content="index,follow,max-image-preview:large">\n'
         '<meta property="og:title" content="' + html.escape(title) + '">\n'
         '<meta property="og:description" content="' + html.escape(desc) + '">\n'
         '<meta property="og:type" content="article">\n'
         '<meta property="og:url" content="' + url + '">\n'
         '<meta property="og:locale" content="en_US">\n'
         '<meta property="og:locale:alternate" content="ar_EG">\n'
         '<meta property="og:image" content="' + imgurl + '">\n'
         '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
         '<meta name="twitter:card" content="summary_large_image">\n'
         '<meta name="twitter:title" content="' + html.escape(title) + '">\n'
         '<meta name="twitter:description" content="' + html.escape(desc) + '">\n'
         '<meta name="twitter:image" content="' + imgurl + '">\n')
    for item in jl:
        h += '<script type="application/ld+json">' + json.dumps(item, ensure_ascii=False) + '</script>\n'
    return h


FIG_CSS = ('.art figure{margin:16px 0 22px;padding:0}'
           '.art figure img{width:100%;height:auto;display:block;border-radius:14px}'
           '.art figcaption{font-size:13px;color:#8A6A4F;margin-top:7px;text-align:center;line-height:1.6}')


def shell(title, desc, inner, canon, jl, img=None, alt_ar=None):
    return ('<!DOCTYPE html>\n<html lang="en" dir="ltr">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            + seo_head(title, desc, canon, jl, img, alt_ar) +
            '<style>' + CSS + '\n'
            '.today{background:linear-gradient(135deg,var(--or),#C2410C);color:#fff;border-radius:18px;padding:22px;margin:24px 0}\n'
            '.today h3{color:#fff;font-size:22px;margin:8px 0}\n.today p{color:#FFE8D6}\n'
            '.today a.go{display:inline-block;background:#fff;color:var(--or);border-radius:12px;padding:8px 22px;font-weight:800;text-decoration:none;margin-top:10px}\n'
            '.chip{display:inline-block;background:#1B2A41;color:#fff;border-radius:999px;padding:2px 14px;font-size:13px;font-weight:800}\n'
            '.soon{opacity:.55}.soon h3 a{color:#8A6A4F;pointer-events:none;text-decoration:none}\n' + FIG_CSS + '\n'
            'html,body{direction:ltr}\nbody{text-align:left}\n'
            '.wrap,.hero,.art,.art p,.art li,.art h1,.art h2,.art h3,.meta,.byline,.crumbs,.note,.foot,.today{text-align:left}\n'
            '.hero h1,.hero p{text-align:center}\n.byline,.foot{text-align:center}\n'
            '.art ul,.art ol{padding-left:22px;padding-right:0}\n'
            '</style>\n</head>\n<body>\n'
            '<div class="topbar"><a class="brand" href="' + SITE + '/en/">Egy Basketball</a>'
            '<a href="' + SITE + '/p/' + HUB_AR + '.html" hreflang="ar" style="font-weight:800">العربية</a></div>\n'
            + inner +
            '\n<div class="foot">A special dossier on <a href="' + SITE + '/en/">Egy Basketball</a> · 16 Days of Activism against Gender-Based Violence · 25 November - 10 December 2026</div>\n</body>\n</html>')


def crumbs(items):
    out = '<nav class="crumbs" aria-label="Breadcrumb" style="font-size:14px;color:#8A6A4F;margin-bottom:6px">'
    out += ' / '.join('<a href="%s" style="color:var(--or);text-decoration:none">%s</a>' % (u, t) for t, u in items)
    return out + '</nav>'


def linkbox(pairs):
    out = '<div style="background:#fff;border:1px solid #F0D9C4;border-radius:14px;padding:14px 16px;margin:22px 0"><b>On the site:</b><ul style="margin:8px 0 0 18px">'
    for label, url in pairs:
        out += '<li style="margin:6px 0"><a href="' + url + '" style="color:#E8590C;font-weight:700">' + label + '</a></li>'
    return out + '</ul></div>'


def hub_jl():
    return [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": "16 Days of Activism: sport against gender-based violence",
         "description": "A daily dossier from 25 November to 10 December 2026 linking women's rights and girls' participation in sport to women's basketball and real site content.",
         "url": SITE + "/en/p/" + HUB_EN + ".html", "inLanguage": "en",
         "isPartOf": {"@type": "WebSite", "name": "Egy Basketball", "url": SITE},
         "about": {"@type": "Thing", "name": "16 Days of Activism against Gender-Based Violence"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/en/"},
            {"@type": "ListItem", "position": 2, "name": "16 Days of Activism", "item": SITE + "/en/p/" + HUB_EN + ".html"}]}]


def art_jl(n, t, lead, img=None):
    pd = str(PUB[n])
    imgurl = (SITE + img) if img else (SITE + '/img/og-default-ar.jpg')
    return [
        {"@context": "https://schema.org", "@type": "NewsArticle",
         "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + "/en/p/" + slug(n) + ".html"},
         "headline": t[:110], "description": lead,
         "datePublished": pd + "T10:00:00+02:00", "dateModified": pd + "T10:00:00+02:00",
         "inLanguage": "en",
         "image": {"@type": "ImageObject", "url": imgurl, "width": 1200, "height": 630},
         "author": {"@type": "Person", "name": "Elhossien Mohamed"},
         "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE},
         "isPartOf": {"@type": "CollectionPage", "name": "16 Days of Activism", "url": SITE + "/en/p/" + HUB_EN + ".html"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/en/"},
            {"@type": "ListItem", "position": 2, "name": "16 Days of Activism", "item": SITE + "/en/p/" + HUB_EN + ".html"},
            {"@type": "ListItem", "position": 3, "name": t}]}]


def build_hub():
    today_day = (TODAY - CAMPAIGN_START).days + 1
    cur = today_day if 1 <= today_day <= min(N, 16) else N
    feat = ''
    if cur and cur in DAYS:
        t, lead = DAYS[cur][0], DAYS[cur][1]
        feat = ('<div class="today"><span class="chip" style="background:#fff;color:var(--or)">Article of the day · ' + fmt(camp_date(cur)) + '</span>'
                '<h3>' + html.escape(t) + '</h3><p>' + lead + '</p>'
                '<a class="go" href="' + slug(cur) + '.html">Read the article</a></div>')
    arch = ''
    for n in range(1, N + 1):
        if n == cur:
            continue
        t, lead = DAYS[n][0], DAYS[n][1]
        arch += ('<div class="day"><div class="num"><span>Day %d</span><small>%s</small></div>'
                 '<div class="ax">%s</div><h3><a href="%s.html">%s</a></h3><p>%s</p></div>'
                 % (n, fmt(camp_date(n)), AXES[(n - 1) % 4], slug(n), t, lead))
    soon = ''
    for n in range(N + 1, 17):
        soon += ('<div class="day soon"><div class="num"><span>Day %d</span><small>%s</small></div>'
                 '<h3>Day %d</h3><p>Publishes %s.</p><small style="color:var(--or);font-weight:700">%s</small></div>'
                 % (n, fmt(camp_date(n)), n, fmt(PUB[n]), fmt(PUB[n])))
    axes_html = ''.join('<div class="axbox"><b>%s</b></div>' % a for a in AXES)
    sec = ''
    if feat:
        sec += '<h2 style="color:var(--or)">Article of the day</h2>' + feat
    if arch:
        sec += '<h2 style="color:var(--or);margin-top:26px">From the archive</h2><div class="grid">' + arch + '</div>'
    if soon:
        sec += '<h2 style="color:var(--or);margin-top:26px">Coming days</h2><div class="grid">' + soon + '</div>'
    inner = ('''
<div class="hero">
<div class="ribbon">A special dossier · 25 November - 10 December 2026</div>
<h1>16 Days of Activism: sport against gender-based violence</h1>
<p>A daily series linking women's rights and girls' participation in sport to women's basketball and to real content on the site: matches, tournaments and teams. A new article every day until 10 December.</p>
''' + SAFETY_BTNS + '''
</div>
<div class="wrap">
''' + crumbs([('Home', SITE + '/en/'), ('16 Days of Activism', SITE + '/en/p/' + HUB_EN + '.html')]) + '''
<p style="font-size:17px;margin-top:6px">The 16 Days of Activism against Gender-Based Violence is an annual international campaign that runs from 25 November, the International Day for the Elimination of Violence against Women, to 10 December, Human Rights Day. In this dossier we translate the campaign's message into the language of the court: sixteen articles, day by day, each tied to real matches, tournaments and teams on our site, and all returning to one fixed reference.</p>
<h2 style="margin-top:26px;color:var(--or)">The four axes</h2>
<div class="axes">''' + axes_html + '''</div>
''' + REFBOX + sec + '''
<div class="note"><b>Editorial principle:</b> this dossier is preventive and educational. We do not link any incident of violence or harassment to a specific match, club or player without documented and carefully reviewed information. Our aim is prevention, awareness and access to protection channels.</div>
<div class="byline">Prepared by: Elhossien Mohamed · Dossier launched 3 December 2026 · Updated daily until 10 December</div>
<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">Contact: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></div>
</div>''')
    os.makedirs(ROOT + '/en/p', exist_ok=True)
    open(ROOT + '/en/p/' + HUB_EN + '.html', 'w', encoding='utf8').write(shell(
        '16 Days of Activism: sport against gender-based violence | Egy Basketball',
        "A special dossier: a daily article from 25 November to 10 December 2026 linking women's rights and girls' participation in sport to women's basketball on Egy Basketball.",
        inner, HUB_EN, hub_jl(), '/img/16days-day01-og.jpg', HUB_AR))


def build_article(n):
    t, lead, body = DAYS[n]
    d = fmt(camp_date(n))
    is_today = (n == (TODAY - CAMPAIGN_START).days + 1)
    chip = ('<span class="badge">Article of the day · Day %d of 16</span>' % n if is_today
            else '<span class="badge" style="background:#1B2A41">Day %d of 16</span>' % n)
    prevl = ('<a href="%s.html">← Day %d: %s</a>' % (slug(n - 1), n - 1, DAYS[n - 1][0])) if n > 1 else '<span></span>'
    if n < 16 and n < N:
        nextl = '<a href="%s.html">Day %d: %s →</a>' % (slug(n + 1), n + 1, DAYS[n + 1][0])
    else:
        nextl = '<a href="%s.html">Back to the full dossier →</a>' % HUB_EN
    aimg = ART_IMG.get(n)
    figure = ''
    if aimg:
        figure = ('<figure style="max-width:' + aimg[4] + ';margin-left:auto;margin-right:auto">'
                  '<img src="' + SITE + aimg[0] + '" alt="' + aimg[2] + '" width="' + str(aimg[5]) + '" height="' + str(aimg[6]) + '" loading="eager" decoding="async" style="width:100%;height:auto;border-radius:14px;display:block">'
                  '<figcaption>' + aimg[3] + '</figcaption></figure>')
        if len(aimg) > 7 and aimg[7] in body:
            _k = body.find(aimg[7]); _ps = body.rfind('<p', 0, _k)
            if _ps > 0:
                body = body[:_ps] + figure + body[_ps:]; figure = ''
    pairs = [(lab, SITE + u) for lab, u in MATCH_LINKS.get(n, [])] + [(lab, SITE + u) for lab, u in SITE_LINKS.get(n, [])]
    inner = ('''
<div class="hero" style="padding:30px 18px 30px">
<div class="ribbon">16 Days of Activism · ''' + d + ''' 2026</div>
<h1 style="font-size:24px">''' + t + '''</h1>
''' + SAFETY_BTNS + '''
</div>
<div class="wrap">
<div class="art">
''' + crumbs([('Home', SITE + '/en/'), ('16 Days of Activism', SITE + '/en/p/' + HUB_EN + '.html'), ('Day ' + str(n), SITE + '/en/p/' + slug(n) + '.html')]) + '''
''' + chip + '''
<div class="meta">''' + d + ''' · Axis: ''' + AXES[(n - 1) % 4] + ''' · Published: ''' + fmt(PUB[n]) + ''' 2026 · <a href="''' + HUB_EN + '''.html" style="color:var(--or)">Full dossier</a></div>
<p class="lead" style="font-size:18px;font-weight:600;color:#7A3A08">''' + lead + '''</p>
''' + figure + body + '''
''' + linkbox(pairs) + '''
''' + REFBOX + '''
<div class="pn">''' + prevl + nextl + '''</div>
<div class="byline">Prepared by: Elhossien Mohamed · "16 Days of Activism: sport against gender-based violence" dossier</div>
<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">Contact: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></div>
</div>
</div>''')
    open(ROOT + '/en/p/' + slug(n) + '.html', 'w', encoding='utf8').write(shell(
        t + ' | 16 Days of Activism | Egy Basketball', lead, inner, slug(n),
        art_jl(n, t, lead, (aimg[1] if aimg else None)), (aimg[1] if aimg else None), ar_slug(n)))


os.makedirs(ROOT + '/en/p', exist_ok=True)
FORCE = '--force' in sys.argv
if not os.path.exists(ROOT + '/en/p/' + HUB_EN + '.html') or FORCE:
    build_hub()
else:
    print('skip existing hub:', ROOT + '/en/p/' + HUB_EN + '.html')
for _n in range(1, N + 1):
    _p = ROOT + '/en/p/' + slug(_n) + '.html'
    if os.path.exists(_p) and not FORCE:
        print('skip existing', _p); continue
    build_article(_n)
print('days16-en: hub + %d articles (through day %d) -> %s/en/p/' % (N, N, ROOT))
