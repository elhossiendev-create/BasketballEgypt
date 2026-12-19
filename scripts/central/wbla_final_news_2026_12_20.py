# -*- coding: utf-8 -*-
"""Publish the WBLA 2026 final preview (Al Ahly v Ferroviario Maputo) in Arabic, English and French.

The Arabic body is the owner's own text, verbatim (via Main, 19 Dec 2026). English and French are
full translations of the same text. Pages are cloned from the existing WBLA semi-final news shell
so the site chrome, share row and analytics stay identical.
Usage: wbla_final_news_2026_12_20.py [ROOT]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'news-wbla-final-ahly-ferroviario-2026-12-20'
IMG = 'wbla-final-ahly-ferroviario-2026-12-20'

CFG = {
 'ar': dict(shell='p/news-wbla-sf-ferroviario-final-2026-12-19.html',
            out='p/%s.html' % SLUG,
            body='/tmp/news/ar.html',
            title='الأهلي على بُعد خطوة من عرش إفريقيا.. مواجهة نارية أمام فيروفياريو مابوتو في نهائي سيدات السلة 2026',
            desc='الأهلي يهزم F.A.P ١٠٨–٦٨ ويبلغ نهائي بطولة إفريقيا للأندية لكرة السلة سيدات 2026، ليلاقي فيروفياريو مابوتو يوم ٢٠ ديسمبر على صالة الأمير عبد الله الفيصل بالقاهرة.',
            alt='كارت نهائي بطولة إفريقيا للأندية لكرة السلة سيدات 2026 — الأهلي × فيروفياريو مابوتو',
            canon='https://egybasketball.com/p/%s.html' % SLUG),
 'en': dict(shell='en/p/en-news-wbla-sf-ferroviario-final-2026-12-19.html',
            out='en/p/en-%s.html' % SLUG,
            body='/tmp/news/en.html',
            title="Al Ahly one step from the African throne: WBLA 2026 final against Ferroviario Maputo",
            desc="Al Ahly beat F.A.P 108-68 to reach the WBLA 2026 final and will meet Ferroviario Maputo on 20 December at Prince Abdallah Al Faisal Sports Hall in Cairo.",
            alt='WBLA 2026 final card - Al Ahly v Ferroviario Maputo',
            canon='https://egybasketball.com/en/p/en-%s.html' % SLUG),
 'fr': dict(shell='en/p/en-news-wbla-sf-ferroviario-final-2026-12-19.html',
            out='fr/p/fr-%s.html' % SLUG,
            body='/tmp/news/fr.html',
            title="Al Ahly à un pas du trône africain : la finale WBLA 2026 face à Ferroviario Maputo",
            desc="Al Ahly a battu F.A.P 108-68 et disputera la finale de la WBLA 2026 face à Ferroviario Maputo le 20 décembre à la salle Prince Abdallah Al Faisal du Caire.",
            alt='Affiche de la finale WBLA 2026 - Al Ahly - Ferroviario Maputo',
            canon='https://egybasketball.com/fr/p/fr-%s.html' % SLUG),
}

for lang, cfg in CFG.items():
    src = io.open(os.path.join(ROOT, cfg['shell']), encoding='utf8').read()
    body = io.open(cfg['body'], encoding='utf8').read()
    img = ('<img src="../img/%s.png" width="1080" height="1350" alt="%s" '
           'style="max-height:520px;width:100%%;object-fit:cover;object-position:top">' % (IMG, cfg['alt']))
    s = src
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % cfg['title'], s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content=".*?"', '<meta name="description" content="%s"' % cfg['desc'], s, count=1, flags=re.S)
    s = re.sub(r'<link rel="canonical" href=".*?"', '<link rel="canonical" href="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:url" content=".*?"', 'property="og:url" content="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:title" content=".*?"', 'property="og:title" content="%s"' % cfg['title'], s, count=1)
    s = re.sub(r'property="og:description" content=".*?"', 'property="og:description" content="%s"' % cfg['desc'], s, count=1)
    s = re.sub(r'name="twitter:title" content=".*?"', 'name="twitter:title" content="%s"' % cfg['title'], s, count=1)
    s = re.sub(r'name="twitter:description" content=".*?"', 'name="twitter:description" content="%s"' % cfg['desc'], s, count=1)
    s = re.sub(r'property="og:image" content="[^"]*"', 'property="og:image" content="https://egybasketball.com/img/%s-og.jpg"' % IMG, s, count=1)
    if lang == 'fr':
        s = s.replace('<html dir=\'ltr\' lang=\'en\'', '<html dir=\'ltr\' lang=\'fr\'').replace('<html lang="en"', '<html lang="fr"')
    # replace the article body, keep the shell around it
    i = s.index("<div class='post-body")
    j = s.index('post-footer', i)
    j = s.rindex('<div', i, j)
    s = s[:i] + "<div class='post-body entry-content float-container'><div class=\"nw\">" + img + body + "</div>" + s[j:]
    out = os.path.join(ROOT, cfg['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, 'w', encoding='utf8').write(s)
    print('written', cfg['out'], len(s))
