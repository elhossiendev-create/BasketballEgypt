# -*- coding: utf-8 -*-
"""English (American) version of the «Fun & Trivia» story: The Squad Cairo 74–82 Alex Elite.

Not a literal translation: the owner asked for American English written fresh, with the jokes
working in English. Team names stay Latin (The Squad Cairo / Alex Elite) and the players are given
their Latin spellings. The page is cloned from the section's own English shell so the header, nav,
share row and CSS stay identical, and it links both ways with the Arabic story.

Usage: en_fun_squad_match_story_2026_12_25.py [ROOT] [--apply]
"""
import html
import io
import os
import re
import sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv

SLUG = 'en-fun-squad-alex-elite-story-2026-12-25'
PAGE = '%s/en/p/%s.html' % (ROOT, SLUG)
SHELL = '%s/en/p/en-fun-the-squad-alexandria-2026-12-22.html' % ROOT
AR = 'fun-squad-alex-elite-story-2026-12-25'
IMG = 'fun-squad-alex-elite-story-2026-12-25-en.jpg'
URL = 'https://egybasketball.com/en/p/%s.html' % SLUG
TITLE = 'We lost the game.. but we won the hangout, the laughs, and the memories'
DESC = ('The Squad Cairo fell 74-82 to Alex Elite at Smouha University City Hall: threes, turnovers, '
        'and a night of stories worth writing down, told by the guy who lived it.')
SIBLINGS = [
    ('en-fun-zawat-cairo-team-2026-12-18', 'Zawat Cairo head to Alexandria: threes in bulk and protests at a referee who is not there'),
    ('en-fun-zawat-cairo-alexandria-2026-12-18', 'Zawat Cairo in Alexandria: one last practice and a very fancy train'),
    ('en-fun-rodelfarag-night-2026-12-04', 'A basketball night with the taste of «the three that did not drop» at Rod El Farag Youth Centre'),
]
E = html.escape

INTRO = ('Yesterday at Smouha University City Hall: great hosting, a loud crowd, real competition, and a '
         'whole lot of laughing. A day that started with basketball ended with more stories than we can '
         'fit in one post.')
MATCH = [
    'First things first: all credit to Alex Elite for the hospitality at Smouha University City Hall. '
    'As for the game itself, let us just say the home team caught a few breaks, seeing as they played in '
    'front of their own crowd, with their own music and, well, their own referees.',
    'Threes were raining. Every make came with a celebration. At some point the confidence level hit '
    '«this is a championship final, not a friendly».',
    'And they turned every turnover we handed out so generously into fast breaks and points. Honestly, '
    'we helped with the score more than we needed to.',
    'Fine, Alex Elite. Enjoy this one. Next game we are bringing our own buses, our own substitutions '
    'and referees from another planet, and we will see who is laughing then.',
]
SOLO = [
    'For The Squad Cairo, it was a night of pure individual genius.',
    'Some guys do not believe in the concept of a substitution. Some are living out their Steph Curry era. '
    'Everybody was sure they could settle the whole thing with one historic three, even with a teammate '
    'standing wide open under the rim the entire possession.',
    '«Pass it to your teammate» was basically a banned phrase, and «sub» was merely a suggestion open for '
    'discussion.',
]
STARS = [
    ('Hesham', 'Four threes. On fire. Every single one of them deserved an early warning for the defense. '
               'The man opened a three-point factory and kept it running all game.'),
    ('Elhussien', 'Saved his calm for the very last second and closed the game with a three. Even when we '
                  'are losing, we are leaving a mark.'),
    ('Mahmoud', 'King of rebounds and blocks under the basket. He turned the paint into a no-go zone for '
                'anyone thinking about stepping inside.'),
    ('Walid', 'King of the bench. He made an impact on the floor and off it, and his presence is not '
              'measured in minutes. A leader with great sportsmanship and great energy.'),
    ('Foush', 'The inside-scoring star and the real reason this whole thing happened. He did not just get '
              'us together to play basketball; the man runs a full tourism project on the side, food tours '
              'and restaurant discoveries included.'),
    ('Gouda', 'A real addition whenever he is on the floor, but he was a victim of the «the ball just will '
              'not pass» phenomenon.'),
    ('Elhussien (the search continues)', 'Gouda\'s partner in the hunt for the lost pass. Both of them kept '
              'moving and opening space, but the GPS was simply out of service.'),
    ('Omran, Hazem and Ghalab', 'Long-range inside players, sprints from the far end, and each one with his '
              'own route to the rim.'),
    ('Karim', 'King of fouls and rebounds. Always present under the basket and in the physical battles, and '
              'shining as usual.'),
]
ENDING = [
    'The result went to Alex Elite, but what we got was bigger than a scoreline: friends together, people '
    'who love the game, laughs, competition and memories.',
    'Thanks to Alex Elite for the hosting and the great game. Next time we will try to bring neutral '
    'referees from another planet so our guests never feel hard done by again.',
    'Thanks to every The Squad Cairo player for the energy and the fight, and a special thanks to Foush '
    'for getting us together and making the day happen.',
    'Congrats to Alex Elite on the win. Enjoy it until the next one.',
    'We will be back, fellas. We came together to play basketball, but the best part was getting together '
    'to have fun, laugh and live a good day.',
    'See you at the next game.. or the next food tour, depending on Foush\'s schedule.',
]
TAGS = '#TheSquadCairo #AlexElite #Basketball'


def body():
    o = ['<h1 class="ts-h1"><span class="ts-h1a">%s</span>'
         '<span class="ts-h1b">The Squad Cairo 74 - 82 Alex Elite</span></h1>' % E(TITLE),
         '<div class="tsx">']
    o.append('<div class="ts-hero"><img src="/img/%s" alt="%s" width="1200" height="630" loading="eager"></div>' % (IMG, E(TITLE)))
    o.append('<p class="ts-cap">The Squad Cairo 74 - 82 Alex Elite, Smouha University City Hall, Alexandria</p>')
    o.append('<p class="dt">Friday 25 December 2026 · Friendly</p>')
    o.append('<div class="ts-box"><p class="ts-bh">Match facts</p>'
             '<div class="ts-r"><span class="ts-k">Score</span><span class="ts-v">The Squad Cairo 74 - 82 Alex Elite</span></div>'
             '<div class="ts-r"><span class="ts-k">Date</span><span class="ts-v">Friday 25 December 2026</span></div>'
             '<div class="ts-r"><span class="ts-k">Venue</span><span class="ts-v">Smouha University City Hall, Alexandria</span></div>'
             '<div class="ts-r"><span class="ts-k">Hosts</span><span class="ts-v">Alex Elite</span></div></div>')
    o.append('<p class="ts-lead">%s</p>' % E(INTRO))
    o.append('<h2>The home team got a little lucky</h2>')
    for p in MATCH:
        o.append('<p>%s</p>' % E(p))
    o.append('<h2>A night of solo creativity</h2>')
    for p in SOLO:
        o.append('<p>%s</p>' % E(p))
    o.append('<h2>Stars of the night</h2><div class="ts-squad">')
    for i, (name, text) in enumerate(STARS, 1):
        o.append('<div class="ts-pl"><span class="ts-n">%d</span><span><b>%s</b><small>%s</small></span></div>'
                 % (i, E(name), E(text)))
    o.append('</div>')
    o.append('<h2>In the end..</h2>')
    for p in ENDING:
        o.append('<p>%s</p>' % E(p))
    o.append('<p style="color:#E8590C;font-weight:800">%s</p>' % E(TAGS))
    o.append('<div class="rel"><b>More stories from the section</b>'
             '<a href="https://egybasketball.com/p/%s.html" hreflang="ar">النسخة العربية: خسرنا الماتش.. بس كسبنا اللمة والضحك والذكريات</a>'
             % AR + ''.join('<a href="https://egybasketball.com/en/p/%s.html">%s</a>' % (s, E(t)) for s, t in SIBLINGS) + '</div>')
    o.append('<!--SHR--><div class="ts-share"><span class="ts-shl">Enjoyed the story? Send the link</span></div>')
    o.append('<div class="byline" style="font-size:13.5px;color:#6b7280;font-weight:700;margin:18px 0 6px;'
             'border-top:1px solid #e5d5c2;padding-top:10px">By Elhussien Mahmoud Mohamed</div>')
    o.append('<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">Contact: '
             '<a href="mailto:elhossien@egybasketball.com" style="color:#E8590C;text-decoration:none">'
             'elhossien@egybasketball.com</a></div>')
    o.append('<p class="src">Source: the owner\'s own post for The Squad Cairo, published here in English. '
             'Published 26 December 2026.</p>')
    o.append('</div>')
    return ''.join(o)


def main():
    s = io.open(SHELL, encoding='utf-8').read()
    s = re.sub(r'<title>[^<]*</title>', '<title>%s | Egy Basketball</title>' % E(TITLE), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + URL + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + E(DESC) + m.group(2), s, count=1)
    s = re.sub(r"(<meta property=['\"]og:title['\"] content=\")[^\"]*(\")", lambda m: m.group(1) + E(TITLE) + ' | Egy Basketball' + m.group(2), s)
    s = re.sub(r"(<meta property=['\"]og:description['\"] content=\")[^\"]*(\")", lambda m: m.group(1) + E(DESC) + m.group(2), s)
    s = re.sub(r"(<meta property=['\"]og:url['\"] content=['\"]?)[^'\"]*(['\"]?)", lambda m: m.group(1) + URL + m.group(2), s)
    s = re.sub(r"(<meta name=['\"]twitter:title['\"] content=\")[^\"]*(\")", lambda m: m.group(1) + E(TITLE) + ' | Egy Basketball' + m.group(2), s)
    s = re.sub(r"(<meta name=['\"]twitter:description['\"] content=\")[^\"]*(\")", lambda m: m.group(1) + E(DESC) + m.group(2), s)
    s = s.replace('https://egybasketball.com/img/fun-the-squad-team-2026-12-22-share.jpg', 'https://egybasketball.com/img/%s' % IMG)
    s = re.sub(r'<h1 class="ts-h1">.*?</h1>',
               '<h1 class="ts-h1"><span class="ts-h1a">%s</span>'
               '<span class="ts-h1b">The Squad Cairo 74 - 82 Alex Elite</span></h1>' % E(TITLE), s, count=1, flags=re.S)
    start = s.index('<style data-ts="1">')
    start = s.index('</style>', start) + len('</style>')
    end = s.index('<!--SHR-->', start)
    s = s[:start] + body() + s[end + len('<!--SHR-->'):]
    if not APPLY:
        print('dry run: would write %s (%d bytes)' % (PAGE, len(s)))
        return 0
    io.open(PAGE, 'w', encoding='utf-8').write(s)
    print('written %s (%d bytes)' % (PAGE, len(s)))
    # two-way link: the Arabic page points at this one instead of the old English preview
    ar_page = '%s/p/%s.html' % (ROOT, AR)
    a = io.open(ar_page, encoding='utf-8').read()
    a = a.replace('en-fun-the-squad-alexandria-2026-12-22.html', SLUG + '.html')
    io.open(ar_page, 'w', encoding='utf-8').write(a)
    print('arabic page now links to', SLUG)
    return 0


if __name__ == '__main__':
    sys.exit(main())
