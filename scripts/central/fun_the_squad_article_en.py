# -*- coding: utf-8 -*-
"""English twin of the «الطرائف» story: The Squad Cairo vs Alexandria Basketball Elite (25 Dec 2026).

Built on the English «الطرائف» shell so it keeps the header, nav, footer, share CSS/JS and the
site styles, then carries the same sections, roster and match box as the Arabic page in English.
Player names stay in Arabic script: those are the only official spellings the team gave us, and
this site never transliterates a player's name on its own.

Also keeps the hreflang pair, the hub card on en/p/en-fun.html and the sitemap entry.

Usage: fun_the_squad_article_en.py [ROOT] [--apply]
"""
import html, io, json, os, re, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'central'))
import news_links as NL

SLUG = 'en-fun-the-squad-alexandria-2026-12-22'
AR_SLUG = 'fun-the-squad-alexandria-2026-12-22'
PAGE = 'en/p/%s.html' % SLUG
SHELL = 'en/p/en-fun-zawat-cairo-team-2026-12-18.html'
TITLE = 'Alexandria × Cairo: a friendly on Friday, 25 December'
DATE_EN = '22 December 2026'
URL = 'https://egybasketball.com/en/p/%s.html' % SLUG
AR_URL = 'https://egybasketball.com/p/%s.html' % AR_SLUG
OG_IMG = 'https://egybasketball.com/img/fun-the-squad-alexandria-2026-12-22-v3-en.jpg'
PHOTO = 'fun-the-squad-team-2026-12-22.jpg'
DESC = ('A friendly game between The Squad Cairo and Alexandria Basketball Elite, Friday 25 December '
        '2026 at 9:00 PM, at the covered hall in Smouha University City, Alexandria.')
E = html.escape

OLD_SLUG = 'en-fun-zawat-cairo-team-2026-12-18'
OLD_TITLE = 'Zawat Cairo head to Alexandria: threes in bulk and protests at a referee who is not there'
OLD_DESC = ("Zawat Cairo's final session at Rod El Farag Youth Center before heading to Alexandria: "
            'threes in bulk, protests at a referee who is not there, a cancelled koshary, and a very '
            'luxurious train.')
OLD_IMG = 'fun-zawat-cairo-alexandria-2026-12-18.jpg'

INTRO = ('From Rod El-Farag to the bride of the Mediterranean: a new trip for The Squad Cairo, who '
         'travel to face Alexandria Basketball Elite Team on the evening of Friday 25 December 2026, '
         'in a friendly game at the covered hall in Smouha University City, Alexandria.')
PREP_H = 'Special preparations before the game'
PREP = [
    ('As part of the build-up, The Squad players put in an extra training session on Monday to raise '
     'their readiness for the challenge ahead, before travelling to Alexandria on Thursday.'),
    ('The Squad is a group of friends brought together by their love of basketball. They used to play '
     'together in the Rod El-Farag area, until those regular games turned into a team with a name and '
     'a spirit of its own.'),
    ('This time the team leaves its usual court for a new experience against a side from Alexandria, '
     'in a game that mixes competition, the fun of the sport and the spirit of friendship.'),
]
SQUAD_H = 'THE SQUAD | THE EXPECTED ROSTER 🏀'
SQUAD_LEAD = 'The Squad go into the game with a roster of 10 players (names as given by the team):'
SQUAD = ['فؤش', 'محمود', 'جودة', 'هشام', 'وليد', 'حازم', 'كريم', 'عمران', 'أحمد غلاب']
CAPTAIN = ('كابتن الحسيني', 'player and head coach')
SQUAD_TAIL = ('The captain, El-Husseini, leads the team as head coach while also playing, an '
              'arrangement that mixes coaching leadership with the spirit of playing together.')
ALEX_H = 'ALEXANDRIA vs CAIRO | BATTLE FOR THE COURT'
ALEX = [
    ('On the other side, Alexandria Basketball Elite Team host the game on their own court in Smouha '
     'University City, in a meeting that brings together basketball players from Cairo and Alexandria.'),
    ('Away from official league calculations, the game carries a competitive edge of its own: a chance '
     'to swap experience and enjoy the sport, with each team wanting to show its best and win.'),
]
DET_H = 'MATCH DETAILS'
DET = [('🏀 The game', 'Alexandria Basketball Elite Team × The Squad Cairo'),
       ('📅 Date', 'Friday 25 December 2026'),
       ('⏰ Tip-off', '9:00 PM'),
       ('📍 Venue', 'Covered hall – Smouha University City'),
       ('🏆 Game type', 'Friendly game')]
LIVE_H = 'LIVE STREAM | WATCH THE GAME 📺'
LIVE_1 = ('Friends and followers can watch the game live online on the Alexandria Basketball Elite '
          'Team YouTube channel.')
LIVE_YT = ('📺 Live channel: <a class="ts-u" href="https://www.youtube.com/@basketballelite00" '
           'rel="nofollow noopener" target="_blank">https://www.youtube.com/@basketballelite00</a>')
LIVE_2 = ('Team news and stream announcements are on their Facebook page: '
          '<a href="https://www.facebook.com/profile.php?id=100086578006574" rel="nofollow noopener" '
          'target="_blank">Alexandria Basketball Elite Team page</a>')
END_H = 'Friday is the day.. and the ball is the judge! 🔥'
END = [
    'From Rod El-Farag to Alexandria: a new trip, and one team brought together by a love of basketball.',
    'Will The Squad come back to Cairo with a win, or will Alex Elite use home court and their crowd '
    'to settle it their way?',
    '<b>Alexandria vs Cairo – Battle for the Court!</b>',
    'Follow the trip, the game and the final score on Egy Basketball.',
    '🏀 Egy Basketball | More Than a Game',
]
RELATED = [('https://egybasketball.com/en/p/en-fun-zawat-cairo-team-2026-12-18.html',
            'Zawat Cairo head to Alexandria: threes in bulk and protests at a referee who is not there'),
           ('https://egybasketball.com/en/p/en-fun-rodelfarag-night-2026-12-04.html',
            'A basketball night with the taste of «the three that did not drop» at Rod El Farag Youth Center')]

# the English shell hides its own <h1> (the design shows the title in a h3.post-title), so the
# headline goes where the shell's visible title was
BODY_H1 = ('<h1 class="ts-h1"><span class="ts-h1a">Alexandria × Cairo: a friendly on Friday</span>'
           '<span class="ts-h1b">The Squad Cairo vs Alexandria Basketball Elite</span></h1>')
H1 = ('<h3 class="post-title entry-title"><span class="h1a">Alexandria × Cairo: a friendly on Friday</span>'
      '<span class="h1b" dir="ltr"><span class="h1n">The Squad Cairo</span> <span class="h1n">vs</span> '
      '<span class="h1n">Alexandria Basketball Elite</span></span></h3>')

CSS = """<style data-ts="1">
.post-title{font-size:22px;line-height:1.5}
.post-title .h1a{display:block}
.post-title .h1b{display:block;direction:ltr;unicode-bidi:isolate;font-size:15px;line-height:1.55;color:#E8590C;margin-top:8px;font-weight:800}
.post-title .h1n{white-space:nowrap}
@media(min-width:641px){.post-title{font-size:26px}.post-title .h1b{font-size:17px}}
.tsx .ts-h1{margin:0 0 6px;font-size:23px;line-height:1.4;color:#16233a;font-weight:800}
.tsx .ts-h1 .ts-h1a{display:block}
.tsx .ts-h1 .ts-h1b{display:block;direction:ltr;unicode-bidi:isolate;font-size:15px;line-height:1.55;color:#E8590C;margin-top:6px;font-weight:800}
.tsx{font-size:17px;line-height:1.95;color:#1B2A41}
.tsx p{margin:0 0 15px}
.tsx h2{font-size:19px;line-height:1.55;margin:30px 0 12px;padding:0 0 7px;border-bottom:3px solid #E8590C;color:#16233a}
.tsx .ts-hero{margin:0 0 10px;border-radius:16px;overflow:hidden;border:2px solid #E8590C;background:#1B2A41;box-shadow:0 8px 22px rgba(27,42,65,.14)}
.tsx .ts-hero img{display:block;width:100%;height:auto;max-height:520px;object-fit:cover;object-position:center 42%}
.tsx .ts-cap{font-size:12.5px;color:#6b7280;margin:0 0 14px;text-align:center}
.tsx .dt{font-size:13.5px;color:#6b7280;font-weight:700;margin:0 0 12px}
.tsx .ts-lead{font-size:18.5px;font-weight:600;line-height:1.9}
.tsx .ts-squad{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0 16px}
.tsx .ts-pl{display:flex;align-items:center;gap:9px;background:#fff;border:1.5px solid #f0c8a8;border-radius:14px;padding:10px 11px;box-shadow:0 2px 6px rgba(27,42,65,.06)}
.tsx .ts-n{flex:0 0 28px;width:28px;height:28px;border-radius:50%;background:#1B2A41;color:#fff;font-weight:800;font-size:13.5px;display:flex;align-items:center;justify-content:center}
.tsx .ts-pl b{display:block;font-size:16px;line-height:1.35}
.tsx .ts-pl small{display:block;font-size:11.5px;color:#8a5a2b;font-weight:700;line-height:1.4}
.tsx .ts-pl.cap{grid-column:1/-1;background:#FFF1E3;border-color:#E8590C}
.tsx .ts-pl.cap .ts-n{background:#E8590C}
.tsx .ts-box{background:#1B2A41;color:#fff;border-radius:18px;padding:16px 16px 8px;margin:18px 0 24px;box-shadow:0 10px 26px rgba(27,42,65,.22)}
.tsx .ts-box .ts-bh{margin:0 0 8px;font-size:15px;color:#FFC9A3!important;font-weight:800;background:none!important;padding:0!important;border:0!important}
.tsx .ts-r{display:grid;grid-template-columns:1fr;gap:1px;padding:11px 0;border-bottom:1px dashed rgba(255,255,255,.22)}
.tsx .ts-r:last-child{border-bottom:0}
.tsx .ts-k{font-size:14px;color:#FFC9A3;font-weight:800;line-height:1.6}
.tsx .ts-v{font-size:17.5px;font-weight:800;line-height:1.55;color:#fff}
.tsx .rel{background:#fff;border:1.5px solid #e5d5c2;border-radius:14px;padding:13px 15px;margin:26px 0 18px}
.tsx .rel b{display:block;margin:0 0 8px;font-size:14.5px;color:#1B2A41}
.tsx .rel a{display:block;font-size:15px;margin:7px 0;line-height:1.6}
.tsx .src{margin:16px 0 0;font-size:12.5px;color:#6b7280;line-height:1.8}
.tsx a{color:#B23A2E;unicode-bidi:isolate}
.tsx a.ts-u{direction:ltr;display:inline-block;unicode-bidi:isolate;overflow-wrap:anywhere;word-break:break-all;font-size:15px;line-height:1.7}
.tsx .ts-share{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:14px 0 4px;padding:10px 12px;background:#FFF4E8;border:1.5px solid #f0c8a8;border-radius:14px}
.tsx .ts-share .ts-shl{font-size:13px;font-weight:800;color:#1B2A41}
.tsx .ts-share .nsh{margin:0}
.tsx .ar{font-family:inherit;direction:rtl;unicode-bidi:isolate}
@media (min-width:641px){
 .tsx{font-size:18px}
 .tsx h2{font-size:22px}
 .tsx .ts-squad{grid-template-columns:repeat(3,1fr)}
 .tsx .ts-r{grid-template-columns:130px 1fr;gap:12px;align-items:baseline}
 .tsx .ts-v{font-size:18px}
}
</style>"""


def sh(tag=''):
    return ('<!--SHR--><div class="ts-share"><span class="ts-shl">%s</span>%s</div>'
            % (tag or 'Share this page', NL.share_row(URL, TITLE, 'en')))


def body_html():
    h = [CSS, '<div class="nw tsx">', BODY_H1,
         '<p class="dt">Fun · %s</p>' % DATE_EN,
         '<figure class="ts-hero" style="margin:0"><img src="../../img/%s" width="1024" height="986" '
         'alt="The Squad Cairo players at their training session at Rod El Farag before facing '
         'Alexandria Basketball Elite in Alexandria"></figure>' % PHOTO,
         '<p class="ts-cap">The Squad Cairo players at their last training session at Rod El Farag</p>',
         sh(),
         '<p class="ts-lead">%s</p>' % E(INTRO),
         '<h2>%s</h2>' % E(PREP_H)]
    h += ['<p>%s</p>' % E(p) for p in PREP]
    h.append('<h2>%s</h2>' % E(SQUAD_H))
    h.append('<p>%s</p>' % E(SQUAD_LEAD))
    cards = []
    for i, name in enumerate(SQUAD, 1):
        cards.append('<div class="ts-pl"><span class="ts-n">%d</span><b class="ar">%s</b></div>'
                     % (i, E(name)))
    cards.append('<div class="ts-pl cap"><span class="ts-n">10</span><span><b class="ar">%s</b>'
                 '<small>%s</small></span></div>' % (E(CAPTAIN[0]), E(CAPTAIN[1])))
    h.append('<div class="ts-squad">%s</div>' % ''.join(cards))
    h.append('<p>%s</p>' % E(SQUAD_TAIL))
    h.append('<h2>%s</h2>' % E(ALEX_H))
    h += ['<p>%s</p>' % E(p) for p in ALEX]
    h.append('<h2>%s</h2>' % E(DET_H))
    h.append('<div class="ts-box">%s</div>'
             % ''.join('<div class="ts-r"><span class="ts-k">%s</span><span class="ts-v">%s</span></div>'
                       % (E(k), E(v)) for k, v in DET))
    h.append('<h2>%s</h2>' % E(LIVE_H))
    h.append('<p>%s</p>' % E(LIVE_1))
    h.append('<p>%s</p>' % LIVE_YT)
    h.append('<p>%s</p>' % LIVE_2)
    h.append('<h2>%s</h2>' % E(END_H))
    for p in END:
        h.append('<p>%s</p>' % p)
    h.append('<div class="rel"><b>More stories about the same team</b>%s</div>'
             % ''.join('<a href="%s">%s</a>' % (u, E(t)) for u, t in RELATED))
    h.append(sh('Liked the story? Send the link'))
    h.append('<p class="src">Source: text from The Squad Cairo (via the site owner). Published: %s. '
             'Arabic original: <a href="../%s.html" hreflang="ar">النسخة العربية</a>.</p>'
             % (DATE_EN, AR_SLUG))
    h.append('</div>')
    return ''.join(h)


def build():
    s = io.open(os.path.join(ROOT, SHELL), encoding='utf8').read()
    i = s.find("<div class='post-body")
    k = s.find("<div class='post-footer", i)
    if i < 0 or k < 0:
        raise SystemExit('shell markers not found in ' + SHELL)
    head, tail = s[:i], s[k:]
    # the shell's own URLs and titles: swapped for ours (this also re-points the العربية switcher
    # and the hreflang="ar"/x-default pair at the Arabic article)
    head = head.replace(OLD_SLUG, SLUG)
    head = head.replace('fun-zawat-cairo-team-2026-12-18', AR_SLUG)
    head = head.replace(OLD_TITLE, TITLE).replace(OLD_DESC, DESC)
    # the shell writes the apostrophe in its description as an HTML entity
    head = head.replace(html.escape(OLD_DESC, quote=True), DESC)
    head = head.replace(OLD_IMG, 'fun-the-squad-alexandria-2026-12-22-v3-en.jpg')
    head = re.sub(r"<h3 class='post-title entry-title'>.*?</h3>",
                  lambda m: H1, head, count=1, flags=re.S)
    extra = ''.join([
        '<meta property="og:site_name" content="Egy Basketball">',
        '<meta property="og:locale" content="en_US">',
        '<meta property="og:locale:alternate" content="ar_EG">',
        '<meta property="og:image" content="', OG_IMG, '">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="', E(TITLE), '">',
        '<meta name="twitter:image" content="', OG_IMG, '">',
        '<meta property="article:published_time" content="2026-12-22T12:00:00+02:00">',
        '<meta property="article:section" content="Fun">',
        '<link rel="alternate" hreflang="en" href="', URL, '">',
        '<link rel="alternate" hreflang="ar" href="', AR_URL, '">',
        '<link rel="alternate" hreflang="x-default" href="', AR_URL, '">',
        '<script type="application/ld+json">', json.dumps({
            "@context": "https://schema.org", "@type": "NewsArticle",
            "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
            "headline": TITLE[:110], "description": DESC,
            "datePublished": "2026-12-22T12:00:00+02:00",
            "dateModified": "2026-12-22T12:00:00+02:00",
            "inLanguage": "en",
            "image": {"@type": "ImageObject", "url": OG_IMG, "width": 1200, "height": 630},
            "author": {"@type": "Person", "name": "Elhossien Mohamed"},
            "publisher": {"@type": "Organization", "name": "Egy Basketball",
                          "url": "https://egybasketball.com/",
                          "logo": {"@type": "ImageObject",
                                   "url": "https://egybasketball.com/img/logo-b-64.png"}},
        }, ensure_ascii=False), '</script>'])
    head = head.replace('</head>', extra + '</head>', 1)
    head = dedupe_social(head)
    head = dedupe_hreflang(head)
    out = head + "<div class='post-body entry-content float-container'>" + body_html() + tail
    # the one allowed mention of the shell's own article is the related-story link
    if OLD_SLUG in out.replace('https://egybasketball.com/en/p/' + OLD_SLUG + '.html', ''):
        import re as _re
        _j = out.find(OLD_SLUG)
        raise SystemExit('old English slug still present: ...%s...'
                         % _re.sub(r'\s+', ' ', out[max(0, _j - 160):_j + 80]))
    if URL not in out:
        raise SystemExit('canonical/og:url missing from the built page')
    if AR_URL not in out:
        raise SystemExit('Arabic hreflang missing from the built page')
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(out)
    return len(out)


def dedupe_social(head):
    """One tag per og:/twitter: key (the shell carries the block twice)."""
    seen = set()

    def repl(m):
        tag = m.group(0)
        km = re.search(r'(?:property|name)=[\'"]([^\'"]+)[\'"]', tag)
        key = km.group(1).lower() if km else ''
        if not (key.startswith('og:') or key.startswith('twitter:')):
            return tag
        if key in seen:
            return ''
        seen.add(key)
        return tag

    return re.sub(r'<meta\b[^>]*>', repl, head)


def dedupe_hreflang(head):
    """One link per hreflang value: the shell carries its own pair, this build adds the real one."""
    seen = set()

    def repl(m):
        v = re.search(r'hreflang="([^"]+)"', m.group(0))
        k = v.group(1) if v else ''
        if k in seen:
            return ''
        seen.add(k)
        return m.group(0)

    return re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', repl, head)


def link_from_hub():
    fp = os.path.join(ROOT, 'en', 'p', 'en-fun.html')
    if not os.path.exists(fp):
        return 'hub: not found'
    s = io.open(fp, encoding='utf8').read()
    if SLUG + '.html' in s:
        return 'hub: already listed'
    card = ('<a class="card" href="%s.html"><b>%s</b><span>%s</span></a>' % (SLUG, E(TITLE), DATE_EN))
    m = re.search(r'(<h1[^>]*>.*?</h1>)', s, re.S)
    if not m:
        return 'hub: heading not found'
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s[:m.end()] + card + s[m.end():])
    return 'hub: card added'


def sitemap():
    fp = os.path.join(ROOT, 'sitemap-pages.xml')
    if not os.path.exists(fp):
        return 'sitemap: not found'
    s = io.open(fp, encoding='utf8').read()
    if URL in s:
        return 'sitemap: already listed'
    entry = '<url><loc>%s</loc><lastmod>2026-12-22</lastmod></url>\n' % URL
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s.replace('</urlset>', entry + '</urlset>'))
    return 'sitemap: entry added'


def main():
    n = build()
    print(PAGE, 'written' if APPLY else 'ready (dry)', n, 'bytes')
    print(link_from_hub())
    print(sitemap())


if __name__ == '__main__':
    main()
