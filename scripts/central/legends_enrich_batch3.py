# -*- coding: utf-8 -*-
"""Batch 3: the last thin legend pages, hand-written from Wikipedia articles read 14 Dec 2026.
Usage: legends_enrich_batch3.py ROOT"""
import re, os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ACC = '14 ديسمبر 2026'
def td(v): return '<td style="border:1px solid #ddd;padding:6px 10px">%s</td>' % v
def row(a, b): return '<tr>%s%s</tr>' % (td(a), td(b))
TBL = '<table style="border-collapse:collapse;margin:10px 0;font-size:15px"><tbody>%s</tbody></table>'
def A(l, u): return '<a href="%s" rel="noopener" target="_blank">%s</a>' % (u, l)

P = {
'ashraf-rabie': dict(ar='أشرف ربيع', en='Ashraf Rabie',
 card=[('الميلاد', '16 يناير 1983 — أسوان (ويكيبيديا)'), ('الطول', '2.06 م (ويكيبيديا)'),
       ('المركز', 'قوة (Power forward) — ويكيبيديا'), ('الأندية', 'الاتحاد، الجزيرة 2013-2017، سموحة 2019 (ويكيبيديا)')],
 intro='أشرف ربيع لاعب قوة من مواليد أسوان 1983، طوله 2.06 م. لعب للاتحاد ثم للجزيرة بين 2013 و2017، ولعب لسموحة في 2019، وكان ضمن قائمة مصر في مونديال 2014.',
 miles=['مونديال 2014 مع منتخب مصر (ويكيبيديا).', 'سبع سنوات مع الجزيرة 2013-2017 (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Ashraf Rabie — الميلاد والطول والمركز والأندية', 'https://en.wikipedia.org/wiki/Ashraf_Rabie')]),
'sherif-genedy': dict(ar='شريف جندي', en='Sherif Genedy',
 card=[('الميلاد', '3 أبريل 1979 (ويكيبيديا)'), ('الطول', '1.88 م (ويكيبيديا)'),
       ('المركز', 'جناح (Guard) — ويكيبيديا'), ('الأندية', 'الجزيرة 2004-2014 (ويكيبيديا)')],
 intro='شريف جندي جناح من مواليد 1979، قضى مسيرته كلها في الجزيرة من 2004 إلى 2014، ولعب مع منتخب مصر في مونديال 2014.',
 miles=['عشر سنوات في الجزيرة 2004-2014 (ويكيبيديا).', 'مونديال 2014 مع منتخب مصر (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Sherif Genedy — الميلاد والطول والمركز والمسيرة', 'https://en.wikipedia.org/wiki/Sherif_Genedy')]),
'rami-ibrahim': dict(ar='رامي إبراهيم', en='Rami Ibrahim',
 card=[('الميلاد', '6 فبراير 1988 (ويكيبيديا)'), ('الطول', '2.03 م (ويكيبيديا)'),
       ('المركز', 'فوروارد (ويكيبيديا)'), ('الأندية', 'الاتحاد السكندري من 2007 (ويكيبيديا)'), ('الرقم', '88 (ويكيبيديا)')],
 intro='رامي إبراهيم فوروارد طوله 2.03 م، يلعب للاتحاد السكندري منذ 2007 ويحمل الرقم 88، وكان ضمن قائمة مصر في مونديال 2014.',
 miles=['مستمر مع الاتحاد السكندري منذ 2007 (ويكيبيديا).', 'مونديال 2014 مع منتخب مصر (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Rami Ibrahim — الميلاد والطول والمركز والرقم', 'https://en.wikipedia.org/wiki/Rami_Ibrahim'),
      ('كورة بلس: الأهلي يعلن رحيل رامي إبراهيم لاعب فريق السلة', 'https://koraplus.com/article/123185/%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A-%D9%8A%D8%B9%D9%84%D9%86-%D8%B1%D8%A7%D8%AD%D9%8A%D9%84-%D8%B1%D8%A7%D9%85%D9%8A-%D8%A5%D8%A8%D8%B1%D8%A7%D9%87%D9%8A%D9%85-%D9%84%D8%A7%D8%B9%D8%A8-%D9%81%D8%B1%D9%8A%D9%82-%D8%A7%D9%84%D8%B3%D9%84%D8%A9')]),
'omar-samhan': dict(ar='عمر سمحان', en='Omar Samhan',
 card=[('الميلاد', '3 نوفمبر 1988 — أوكلاند، كاليفورنيا (ويكيبيديا)'), ('الطول والوزن', '2.16 م / 122 كجم (ويكيبيديا)'),
       ('المركز', 'سنتر (ويكيبيديا)'), ('الكلية', 'Saint Mary\'s 2006-2010 (ويكيبيديا)'), ('الاحتراف', '2010-2019 (ويكيبيديا)')],
 intro='عمر سمحان مصري أمريكي من مواليد أوكلاند بكاليفورنيا، طوله 2.16 م ويلعب في مركز السنتر. صنع اسمه في جامعة Saint Mary\'s حيث كان أفضل لاعب دفاعي في مؤتمر الساحل الغربي 2010 وذكرته Associated Press في قائمة الشرف، وفي موسمه الأخير سجل 21.5 نقطة و11.1 متابعة في المباراة. انضم لمنتخب مصر في 2011، ولعب احترافيا من 2010 إلى 2019 في ليتوانيا وألمانيا والفلبين وأستراليا وبلجيكا والمكسيك، وفاز بالدوري المصري مع سبورتنج الإسكندرية 2015.',
 miles=['21.5 نقطة و11.1 متابعة في مباراة موسمه الأخير بجامعة Saint Mary\'s (ويكيبيديا).',
        'أفضل لاعب دفاعي في مؤتمر الساحل الغربي 2010 (ويكيبيديا).',
        'بطل الدوري الليتواني وبطولة البلطيق 2011 مع Žalgiris (ويكيبيديا).',
        'بطل الدوري المصري 2015 مع سبورتنج الإسكندرية (ويكيبيديا).',
        'انضم لمنتخب مصر 2011 (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Omar Samhan — الميلاد والطول والمسيرة والإنجازات', 'https://en.wikipedia.org/wiki/Omar_Samhan'),
      ('FIBA: بطاقة اللاعب', 'https://www.fiba.basketball/en/players/187384-omar-hassan-samhan')]),
'abdel-nader': dict(ar='عبد الرحمن نادر', en='Abdel Nader',
 card=[('الميلاد', '25 سبتمبر 1993 — الإسكندرية (ويكيبيديا)'), ('الطول والوزن', '1.96 م / 102 كجم (ويكيبيديا)'),
       ('المركز', 'فوروارد صغير (ويكيبيديا)'), ('الكلية', 'Northern Illinois 2011-2013 ثم Iowa State 2014-2016 (ويكيبيديا)'),
       ('الدرافت', 'الجولة الثانية، الاختيار 58، بوسطن سلتيكس 2016 (ويكيبيديا)'), ('الاحتراف', '2016-2024 (ويكيبيديا)')],
 intro='عبد الرحمن نادر مصري أمريكي من مواليد الإسكندرية 1993، لعب في Northern Illinois ثم Iowa State، واختاره بوسطن سلتيكس في الجولة الثانية من درافت 2016 (الاختيار 58). لعب في NBA لسلتيكس وأوكلاهوما سيتي ثاندر وفينيكس صنز، وأنهى مسيرته مع South East Melbourne Phoenix في 2023-2024، وهو واحد من لاعبين مصريين فقط لعبا في NBA والآخر علاء عبد النبي.',
 miles=['اختيار 58 في درافت 2016 لبوسطن سلتيكس (ويكيبيديا).',
        'أفضل لاعب صاعد في دوري التطوير NBA D-League 2017 (ويكيبيديا).',
        'لعب لسلتيكس 2017-2018 وثاندر 2018-2020 وصنز 2020-2022 (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Abdel Nader — الميلاد والدرافت والمسيرة', 'https://en.wikipedia.org/wiki/Abdel_Nader'),
      ('FIBA: بطاقة اللاعب', 'https://www.fiba.basketball/en/players/340624-abdel-nader'),
      ('في الجول: تقرير عن عبد الرحمن نادر', 'https://www.filgoal.com/articles/478995')]),
}

def build(slug, d):
    f = os.path.join(ROOT, 'p', 'legend-%s.html' % slug)
    s = open(f, encoding='utf8').read()
    m = re.search(r'EBA-\d+', s); code = m.group(0) if m else 'EBA'
    h = ['<div class="nw">', '<p><b>أرشيف كرة السلة المصرية %s</b></p>' % code,
         '<p>%s</p>' % d['intro'], '<h2>بطاقة اللاعب</h2>',
         TBL % ''.join(row(a, b) for a, b in d['card']),
         '<h2>أبرز المحطات</h2><ul>' + ''.join('<li>%s</li>' % x for x in d['miles']) + '</ul>',
         '<h2>المصادر</h2><ul>' + ''.join('<li>%s</li>' % A(l, u) for l, u in d['src']) + '</ul>',
         '<p style="font-size:13px;color:#6b7280">كل المصادر اطّلع عليها في %s.</p>' % ACC,
         '<p><b>الملف مفتوح للاستكمال.</b> أي معلومة موثقة بمصدر منشور نضيفها هنا. للتصحيح أو الإضافة: <a href="contact.html">تواصل معنا</a>.</p>',
         '<p><a href="legends.html">← كل ملفات أساطير كرة السلة المصرية</a></p>',
         '<p class="dt">آخر تحديث: %s · إعداد: الحسين محمود محمد</p>' % ACC, '</div>']
    body = ''.join(h)
    i = s.find('<div class="nw">'); j = s.find('<div class="nsh">', i)
    if i < 0 or j < 0: print('no markers', slug); return False
    s = s[:i] + body + s[j:]
    title = '%s — أسطورة كرة السلة المصرية | Egy Basketball' % d['ar']
    desc = '%s (%s): %s. ملف موثق بمصادر منشورة.' % (d['ar'], d['en'], d['intro'][:110].rsplit('،', 1)[0])
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    open(f, 'w', encoding='utf8').write(s)
    return True

n = sum(1 for slug, d in P.items() if build(slug, d))
print('batch3 enriched', n, 'of', len(P))
