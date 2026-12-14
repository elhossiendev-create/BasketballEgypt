# -*- coding: utf-8 -*-
"""Batch 4: build علاء عبد النبي (Alaa Abdelnaby) as a full profile and enrich ميدو طه.
Facts from en.wikipedia (Alaa Abdelnaby) and ar.wikipedia + FIBA 3x3 (Mido Taha), read 14 Dec 2026."""
import re, os, sys, shutil
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ACC = '14 ديسمبر 2026'
def td(v): return '<td style="border:1px solid #ddd;padding:6px 10px">%s</td>' % v
def row(a, b): return '<tr>%s%s</tr>' % (td(a), td(b))
def hrow(c): return '<tr>%s</tr>' % ''.join('<th style="border:1px solid #ddd;padding:6px 10px;background:#f3f4f6">%s</th>' % x for x in c)
TBL = '<table style="border-collapse:collapse;margin:10px 0;font-size:15px"><tbody>%s</tbody></table>'
def A(l, u): return '<a href="%s" rel="noopener" target="_blank">%s</a>' % (u, l)

ALAA = dict(
 ar='علاء عبد النبي', en='Alaa Abdelnaby', code='EBA-089',
 intro='علاء عبد النبي من مواليد الإسكندرية 1968، هاجر مع أسرته لأمريكا في الثانية من عمره، ولعب في جامعة دوق من 1986 إلى 1990 قبل أن يختاره بورتلاند في الجولة الأولى من درافت 1990 (الاختيار 25). لعب خمس سنوات في NBA مع بورتلاند وميلووكي وبوسطن وساكرامنتو وفيلادلفيا، ثم في اليونان وفرنسا ودوري التطوير، وهو واحد من مصريين اتنين فقط لعبوا في NBA والثاني عبد الرحمن نادر.',
 card=[('الميلاد', '24 يونيو 1968 — الإسكندرية (ويكيبيديا)'), ('الطول والوزن', '2.08 م / 109 كجم (ويكيبيديا)'),
       ('المركز', 'قوة / سنتر (ويكيبيديا)'), ('الكلية', 'دوق 1986-1990 (ويكيبيديا)'),
       ('الدرافت', 'الجولة الأولى، الاختيار 25، بورتلاند 1990 (ويكيبيديا)'),
       ('الاحتراف', '1990-2000 (ويكيبيديا)'), ('الأرقام', '31 و5 و4 و30 (ويكيبيديا)')],
 clubs=[('1990-1992', 'بورتلاند ترايل بليزرز'), ('1992', 'ميلووكي باكس'), ('1992-1994', 'بوسطن سلتيكس'),
        ('1994-1995', 'ساكرامنتو كينجز'), ('1995', 'فيلادلفيا 76ers'), ('1995-1996', 'Papagou BC (اليونان)'),
        ('1996-1997', 'Omaha Racers'), ('1997-1998', 'Olympique Antibes (فرنسا)'), ('1999-2000', 'Idaho Stampede')],
 nums=[('نقاط', '1465 نقطة في مسيرته في NBA بمعدل 5.7 في المباراة'), ('متابعات', '846 متابعة بمعدل 3.3'),
       ('تمريرات حاسمة', '85 تمريرة بمعدل 0.3')],
 miles=['اختيار 25 في درافت 1990 من بورتلاند (ويكيبيديا).',
        'الفريق الثالث في تشكيلة All-ACC 1990 وMcDonald\'s All-American 1986 (ويكيبيديا).',
        'يعمل الآن محللا لكرة السلة مع NBCS Philadelphia وCBS Sports Network وWestwood One (ويكيبيديا).'],
 src=[('ويكيبيديا الإنجليزية: Alaa Abdelnaby — الميلاد والدرافت والمسيرة والإحصاءات', 'https://en.wikipedia.org/wiki/Alaa_Abdelnaby')],
)

MIDO = dict(
 ar='ميدو طه', en='Mido Taha', code=None,
 intro='محمد طه إبراهيم عبد الرحمن محمد، المعروف بميدو طه، من مواليد الإسكندرية 7 يونيو 1998، طوله 1.80 م ويلعب صانع ألعاب. بدأ في ناشئي الاتحاد السكندري وعمره سبع سنوات وصعد للفريق الأول، ولعب مع الاتحاد في دوري إفريقيا للأندية (BAL) موسم 2024-25 قبل إصابة أنهت موسمه، وجدد عقده مع النادي في 19 يناير 2025 لثلاثة مواسم. مثّل مصر في بطولة أفريقيا تحت 18 سنة 2014 ومونديال تحت 19 سنة 2015، وكان أول ظهور له مع المنتخب الأول في 2018، وآخر مشاركاته أفروباسكت 2025. وفي 3×3 كان ضمن منتخب مصر الذي أخذ ذهبية كأس أفريقيا 3×3 بالقاهرة في 3 ديسمبر 2023، وسجل 6 نقاط في النهائي أمام نيجيريا (18-15).',
 card=[('الاسم الكامل', 'محمد طه إبراهيم عبد الرحمن محمد (ويكيبيديا)'), ('الميلاد', '7 يونيو 1998 — الإسكندرية (ويكيبيديا)'),
       ('الطول', '1.80 م (ويكيبيديا)'), ('المركز', 'صانع ألعاب (ويكيبيديا)'), ('النادي', 'الاتحاد السكندري (ويكيبيديا)')],
 clubs=None,
 nums=None,
 miles=['صعد من ناشئي الاتحاد السكندري إلى الفريق الأول (ويكيبيديا).',
        'جدد عقده مع الاتحاد لثلاثة مواسم في 19 يناير 2025 (ويكيبيديا).',
        'ذهبية كأس أفريقيا 3×3 بالقاهرة 3 ديسمبر 2023، و6 نقاط في النهائي أمام نيجيريا (FIBA 3x3).',
        'أول مباراة مع المنتخب الأول في 2018، وأفروباسكت 2025 آخر مشاركاته (ويكيبيديا).'],
 src=[('ويكيبيديا العربية: ميدو طه — الميلاد والطول والمركز والمسيرة', 'https://ar.wikipedia.org/wiki/%D9%85%D9%8A%D8%AF%D9%88_%D8%B7%D9%87'),
      ('FIBA 3x3: مصر وكينيا تحصدان الذهب في كأس أفريقيا 3x3 بالقاهرة (3 ديسمبر 2023)', 'https://fiba3x3.com/en/news/2023/egypt-and-kenya-win-gold-at-fiba-3x3-africa-cup-2023.html'),
      ('في الجول: ميدو طه عن نهائي الدوري المرتبط (1 ديسمبر 2026)', 'https://www.filgoal.com/articles/543012')],
)

def body_html(d):
    h = ['<div class="nw">', '<p><b>أرشيف كرة السلة المصرية %s</b></p>' % d['code'], '<p>%s</p>' % d['intro'],
         '<h2>بطاقة اللاعب</h2>', TBL % ''.join(row(a, b) for a, b in d['card'])]
    if d.get('clubs'):
        h += ['<h2>مشواره مع الأندية</h2>', TBL % (hrow(['السنوات', 'النادي']) + ''.join('<tr>%s%s</tr>' % (td(y), td(c)) for y, c in d['clubs']))]
    if d.get('nums'):
        h += ['<h2>أرقامه في NBA</h2>', TBL % ''.join(row(a, b) for a, b in d['nums']),
              '<p style="font-size:13px;color:#6b7280">الأرقام إجماليات مسيرته في NBA من ويكيبيديا، اطّلع عليها في %s.</p>' % ACC]
    h += ['<h2>أبرز المحطات</h2><ul>' + ''.join('<li>%s</li>' % x for x in d['miles']) + '</ul>',
          '<h2>المصادر</h2><ul>' + ''.join('<li>%s</li>' % A(l, u) for l, u in d['src']) + '</ul>',
          '<p style="font-size:13px;color:#6b7280">كل المصادر اطّلع عليها في %s.</p>' % ACC,
          '<p><b>الملف مفتوح للاستكمال.</b> أي معلومة موثقة بمصدر منشور نضيفها هنا. للتصحيح أو الإضافة: <a href="contact.html">تواصل معنا</a>.</p>',
          '<p><a href="legends.html">← كل ملفات أساطير كرة السلة المصرية</a></p>',
          '<p class="dt">آخر تحديث: %s · إعداد: الحسين محمود محمد</p>' % ACC, '</div>']
    return ''.join(h)

def apply(f, d, slug):
    s = open(f, encoding='utf8').read()
    i = s.find('<div class="nw">'); j = s.find('<div class="nsh">', i)
    if i < 0 or j < 0: return False
    s = s[:i] + body_html(d) + s[j:]
    title = '%s — أسطورة كرة السلة المصرية | Egy Basketball' % d['ar']
    desc = '%s (%s): %s. ملف موثق بمصادر منشورة.' % (d['ar'], d['en'], d['intro'][:110].rsplit('،', 1)[0])
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    open(f, 'w', encoding='utf8').write(s)
    return True

# 1) Alaa Abdelnaby: rebuild from the Abdel Nader shell
src = os.path.join(ROOT, 'p', 'legend-abdel-nader.html')
dst = os.path.join(ROOT, 'p', 'legend-alaa-abdelnaby.html')
s = open(src, encoding='utf8').read()
s = s.replace('legend-abdel-nader', 'legend-alaa-abdelnaby')
open(dst, 'w', encoding='utf8').write(s)
print('alaa built', apply(dst, ALAA, 'alaa-abdelnaby'))
# 2) Mido Taha
mido = os.path.join(ROOT, 'p', 'legend-mido-taha.html')
s2 = open(mido, encoding='utf8').read()
code = re.search(r'EBA-\d+', s2)
MIDO['code'] = code.group(0) if code else 'EBA'
print('mido built', apply(mido, MIDO, 'mido-taha'))
