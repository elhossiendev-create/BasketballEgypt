# -*- coding: utf-8 -*-
"""Batch 2: enrich legend pages that have FIBA player pages but a thin body.
Content is generated only from FIBA player records (data/legends_fiba_stats.json, read 14 Dec 2026)
and the page's existing published links. Usage: legends_enrich_batch2.py ROOT"""
import re, json, os, sys, html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ACC = '14 ديسمبر 2026'
DATA = json.load(open(os.path.join(ROOT, 'data/legends_fiba_stats.json'), encoding='utf8'))

MONTHS = {'Jan': 'يناير', 'Feb': 'فبراير', 'Mar': 'مارس', 'Apr': 'أبريل', 'May': 'مايو', 'Jun': 'يونيو',
          'Jul': 'يوليو', 'Aug': 'أغسطس', 'Sep': 'سبتمبر', 'Oct': 'أكتوبر', 'Nov': 'نوفمبر', 'Dec': 'ديسمبر'}

def ar_date(s):
    m = re.match(r'([A-Z][a-z]{2}) (\d{1,2}), (\d{4})', s or '')
    if not m: return None
    return '%d %s %s' % (int(m.group(2)), MONTHS.get(m.group(1), m.group(1)), m.group(3))


def ev_ar(e):
    x = e
    x = re.sub(r"FIBA Women[\u2019']s Afro[Bb]asket", 'أفروباسكت سيدات', x)
    x = re.sub(r'FIBA U(\d\d) Women.s African Championship', r'بطولة أفريقيا للسيدات تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) African Women.s Championship', r'بطولة أفريقيا للسيدات تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) Women.s Basketball World Cup', r'مونديال السيدات تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) Basketball World Cup', r'مونديال تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) World Championship', r'مونديال تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) Women.s African Championship', r'بطولة أفريقيا للسيدات تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) (Women.s )?AfroBasket', r'أفروباسكت تحت \1 سنة', x)
    x = re.sub(r'FIBA U(\d\d) (Women.s )?African Championship', r'بطولة أفريقيا تحت \1 سنة', x)
    x = x.replace('FIBA Basketball World Cup', 'كأس العالم')
    x = x.replace('FIBA Women.s Basketball League Africa', 'دوري أفريقيا للسيدات للأندية')
    x = x.replace('FIBA Intercontinental Cup', 'كأس القارات للأندية')
    x = x.replace('FIBA Africa Basketball League', 'دوري أفريقيا للأندية')
    x = x.replace('FIBA Africa Cup for Men.s Clubs', 'كأس أفريقيا للأندية')
    x = x.replace('FIBA Women.s AfroBasket', 'أفروباسكت سيدات')
    x = x.replace('Afrobasket Women', 'أفروباسكت سيدات')
    x = x.replace('FIBA AfroBasket', 'أفروباسكت')
    x = x.replace('Afrobasket', 'أفروباسكت')
    x = x.replace('African Championship for Men', 'بطولة أفريقيا للرجال')
    x = x.replace('African Championship for Women', 'بطولة أفريقيا للسيدات')
    x = x.replace('African Qualifiers', 'التصفيات الأفريقية')
    x = x.replace('Olympic Games : Tournament for Men', 'أولمبياد رجال')
    x = x.replace('Olympic Games : Tournament for Women', 'أولمبياد سيدات')
    x = x.replace('European Championship for Men', 'يوروباسكت')
    x = x.replace('World Championship for Men', 'مونديال الرجال')
    x = x.replace('World Championship for Women', 'مونديال السيدات')
    x = re.sub(r'\s*Qualifiers\s*', ' — التصفيات ', x)
    x = x.replace(' - ', ' — ')
    x = re.sub(r'\s+التصفيات', ' — التصفيات', x)
    x = re.sub(r'(-\s*—|—\s*-)+', '—', x)
    x = re.sub(r'(—\s*)+', '— ', x)
    x = re.sub(r'\s+', ' ', x).strip(' —-')
    return x

def td(v): return '<td style="border:1px solid #ddd;padding:6px 10px">%s</td>' % v
def row(a, b): return '<tr>%s%s</tr>' % (td(a), td(b))
def hrow(cols): return '<tr>%s</tr>' % ''.join('<th style="border:1px solid #ddd;padding:6px 10px;background:#f3f4f6">%s</th>' % c for c in cols)
TBL = '<table style="border-collapse:collapse;margin:10px 0;font-size:15px"><tbody>%s</tbody></table>'
def A(lbl, url): return '<a href="%s" rel="noopener" target="_blank">%s</a>' % (url, lbl)

# slug -> (arabic name, gender, club note or None)
WHO = {
 'sami-mansour': ('سامي إبراهيم منصور', 'm', None),
 'george-chalhoub': ('جورج جان شلهوب', 'm', None),
 'zaki-harari': ('زكي حريري «زوزي»', 'm', None),
 'abdel-meguid-amir': ('عبد المجيد أمير', 'm', None),
 'ahmed-khalaf': ('أحمد خلف «بيبو»', 'm', None),
 'amr-zahran': ('عمرو زهران', 'm', 'الأهلي'),
 'laila-khalifa': ('ليلى خليفة', 'f', None),
 'mohamed-ismail': ('محمد إسماعيل', 'm', None),
 'tamer-moustafa': ('تامر مصطفى', 'm', None),
 'omar-samhan': ('عمر سمحان', 'm', None),
 'farida-abdelnabi': ('فريدة عبد النبي', 'f', None),
 'aya-elfiky': ('آية الفقي', 'f', 'سبورتنج'),
 'tamara-ibrahim': ('تمارا إبراهيم', 'f', 'الأهلي سبورتنج'),
 'ehab-amin': ('إيهاب أمين', 'm', None),
 'assem-marei': ('عاصم مرعي', 'm', None),
 'youssef-aboushousha': ('يوسف شوشة', 'm', None),
 'amr-el-gendy': ('عمرو الجندي', 'm', None),
 'patrick-gardner': ('باتريك جاردنر', 'm', None),
 'mohab-yasser': ('مهاب ياسر', 'm', None),
 'abdel-nader': ('عبد الرحمن نادر', 'm', None),
 'anas-mahmoud': ('أنس محمود', 'm', None),
 'armand-catafago': ('أرماند كاتافاجو', 'm', None),
 'ahmed-yasser-abdelwahab': ('أحمد ياسر عبد الوهاب', 'm', None),
 'mostafa-meshaal': ('مصطفى مشعل', 'm', None),
 'hala-elshaarawy': ('هالة الشعراوي', 'f', None),
 'haytham-kamal': ('هيثم كمال', 'm', None),
 'moamen-abouelanin': ('مؤمن أبو العينين', 'm', None),
 'omar-oraby': ('عمر عرابي', 'm', None),
 'ramy-gunady': ('رامي جنادي', 'm', None),
}

def by_url(slug):
    # page holds the FIBA url; find its record
    s = open(os.path.join(ROOT, 'p', 'legend-%s.html' % slug), encoding='utf8').read()
    m = re.search(r'https://www\.fiba\.basketball[^"\']*?/(\d+[a-z0-9-]+)', s)
    if not m: return None
    pid = m.group(1)
    return DATA.get(pid)

def build(slug):
    name, g, club = WHO[slug]
    rec = by_url(slug)
    if not rec or not rec.get('rows'):
        print('no fiba record', slug); return False
    f = os.path.join(ROOT, 'p', 'legend-%s.html' % slug)
    s = open(f, encoding='utf8').read()
    code = (re.search(r'EBA-\d+', s) or [None])
    code = code.group(0) if hasattr(code, 'group') else 'EBA'
    rows = [r for r in rec['rows'] if r['ppg'] not in ('-', '')]
    dob = ar_date(rec.get('dob'))
    pron = 'لاعبة' if g == 'f' else 'لاعب'
    best = max(rows, key=lambda r: float(r['ppg'])) if rows else None
    intro = '%s %s كرة سلة %s. ' % (name, pron, 'مصرية' if g == 'f' else 'مصري')
    if dob: intro += 'من مواليد %s. ' % dob
    nn = len(rec['rows'])
    intro += 'سجل FIBA يوثق %d %s مع المنتخب' % (nn, 'مشاركات' if 3 <= nn <= 10 else 'مشاركة')
    if best:
        intro += '، أعلاها %s بمعدل %s نقطة في المباراة' % (ev_ar(best['event']), best['ppg'])
    intro += '.'
    if club: intro += ' ولبس قميص %s في بطولات الأندية (FIBA).' % club
    card = [row('الاسم', name), row('الميلاد', (dob + ' (FIBA)') if dob else 'غير منشور في المصادر المتاحة')]
    if club: card.append(row('النادي', club + ' (FIBA — بطولات الأندية)'))
    html_ = ['<div class="nw">', '<p><b>أرشيف كرة السلة المصرية %s</b></p>' % code,
             '<p>%s</p>' % intro, '<h2>بطاقة اللاعب</h2>', TBL % ''.join(card)]
    trows = [hrow(['السنة', 'البطولة', 'مباريات', 'نقاط/مباراة', 'متابعات/مباراة'])]
    for r in rec['rows']:
        trows.append('<tr>%s%s%s%s%s</tr>' % (td(r['year']), td(ev_ar(r['event'])), td(r['gp']), td(r['ppg']), td(r['rpg'])))
    html_ += ['<h2>المشاركات مع المنتخب والأندية</h2>', TBL % ''.join(trows),
              '<p style="font-size:13px;color:#6b7280">كل الأرقام من سجل FIBA للاعب، اطّلع عليه في %s. الشرطة تعني أن المصدر لا ينشر رقما.</p>' % ACC]
    if best:
        html_ += ['<h2>أبرز المحطات</h2><ul><li>أعلى معدل تهديفي: %s نقطة في المباراة في %s (%s مباراة).</li></ul>'
                  % (best['ppg'], ev_ar(best['event']), best['gp'])]
    links = re.findall(r'<li><a href="(https?://[^"]+)"[^>]*>([^<]*)</a></li>', s)
    seen = []
    for u, lbl in links:
        if 'fiba.basketball' in u: continue
        if any(u == x[0] for x in seen): continue
        seen.append((u, lbl))
    srcs = [A('FIBA: سجل اللاعب ومبارياته مع المنتخب', rec['url'])] + [A(lbl, u) for u, lbl in seen]
    html_ += ['<h2>المصادر</h2><ul>' + ''.join('<li>%s</li>' % x for x in srcs) + '</ul>',
              '<p style="font-size:13px;color:#6b7280">كل المصادر اطّلع عليها في %s.</p>' % ACC,
              '<p><b>الملف مفتوح للاستكمال.</b> أي معلومة موثقة بمصدر منشور نضيفها هنا. للتصحيح أو الإضافة: <a href="contact.html">تواصل معنا</a>.</p>',
              '<p><a href="legends.html">← كل ملفات أساطير كرة السلة المصرية</a></p>',
              '<p class="dt">آخر تحديث: %s · إعداد: الحسين محمود محمد</p>' % ACC, '</div>']
    body = ''.join(html_)
    i = s.find('<div class="nw">'); j = s.find('<div class="nsh">', i)
    if i < 0 or j < 0:
        print('no body markers', slug); return False
    s = s[:i] + body + s[j:]
    title = '%s — أسطورة كرة السلة المصرية | Egy Basketball' % name
    desc = '%s (%s): %s' % (name, pron, ('مواليد %s. ' % dob if dob else '') + 'مشاركاته وأرقامه مع المنتخب من سجل FIBA، مع مصادر مؤرخة.')
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    open(f, 'w', encoding='utf8').write(s)
    return True

n = 0
for slug in WHO:
    if build(slug): n += 1
print('batch2 enriched', n, 'of', len(WHO))
