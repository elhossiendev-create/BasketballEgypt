# -*- coding: utf-8 -*-
"""WBLA 2026 club data on the 12 team pages, Arabic and English (owner via Main 2026-12-10).

Source: the owner's own spreadsheet (WBLA-2026-club-data), sheet 1. Every value below is copied
from that sheet. Owner's rules, applied here:
  - plain information only: no conflict notes, no "under review" labels, no alternates;
  - a value that is not actually an honour (a qualification note, a participation line) is not
    forced into an honours row, and an unsupported value leaves its field off;
  - byline on the page: «إعداد: الحسين محمود محمد» (AR) and «Elhossien Mohamed» (EN).

Usage: wbla_club_data.py ROOT [--dry]
Idempotent: a page that already carries data-wb="1" is skipped.
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv

AR = 'إعداد: الحسين محمود محمد'
EN = 'Elhossien Mohamed'

# page id -> fields. Missing key = leave that row off the page.
DATA = {
    '615': {
        'dom_ar': '27 دوري مصري (آخرها 2024/25)، 18 كأس مصر (آخرها 2024/25)، 11 دوري المرتبط (آخرها 2025/26)، 4 كأس سوبر (آخرها 2024)',
        'cont_ar': 'بطلة WBLA 2025، وصيفة 2024، ثالث 2019؛ بطلة الأندية العربية 1996',
        'cur_ar': 'وصيف الدوري المصري 2025/26 (خسارة النهائي بثلاث مباريات دون رد أمام سبورتنج، خسرت المباراة الثالثة 69 مقابل 79 في 12 مايو 2026)، ووصيف كأس مصر والسوبر أمام سبورتنج',
        'note_ar': 'حاملة اللقب والمستضيفة؛ ملعبها صالة الأهلي بالجزيرة (2500 متفرج)',
        'dom_en': '27 Egyptian league titles (last 2024/25), 18 Egypt Cups (last 2024/25), 11 linked-league titles (last 2025/26), 4 Super Cups (last 2024)',
        'cont_en': 'WBLA champions 2025, runners-up 2024, third 2019; Arab club champions 1996',
        'cur_en': 'Runners-up in the Egyptian league 2025/26 (lost the final 3-0 to Sporting, 69-79 in game three on 12 May 2026), and runners-up in the Egypt Cup and Super Cup behind Sporting',
        'note_en': 'Reigning champions and hosts; plays at the Al Ahly hall in Gezira (2,500 seats)',
    },
    '616': {
        'dom_ar': '7 كأس الكونغو (2013، 2020، 2021، 2022، 2023، 2025، 2026)، ودوري كينشاسا Liprobakin مرتين (2019/20، 2025/26)',
        'cur_ar': 'بطلة Liprobakin 2025/26 (70 مقابل 36 على هاتاري في 22 أغسطس 2026) وبطلة كأس الكونغو 2026',
        'note_ar': 'الاسم الكامل Basketball Club Caisse Nationale de Sécurité Sociale، والاسم السابق INSS، واللقب Les Amazones؛ تسيطر على سلة السيدات في الكونغو منذ 2020',
        'dom_en': '7 Congo Cups (2013, 2020, 2021, 2022, 2023, 2025, 2026), and the Kinshasa Liprobakin league twice (2019/20, 2025/26)',
        'cur_en': 'Liprobakin 2025/26 champions (70-36 over Hatari on 22 August 2026) and Congo Cup 2026 winners',
        'note_en': 'Full name Basketball Club Caisse Nationale de Sécurité Sociale, formerly INSS, nicknamed Les Amazones; has dominated women\'s basketball in Congo since 2020',
    },
    '617': {
        'drop_founded': True,
        'dom_ar': 'بطلة كوت ديفوار 2025 و2026 (تتويج متتالٍ)، وثنائية الكأس والدوري 2025، وكأس كوت ديفوار 2023',
        'cur_ar': 'بطلة 2026: 67 مقابل 54 ثم 66 مقابل 63 بعد وقت إضافي أمام SOA (6 و7 يونيو 2026)، والأولى في الدوري المنتظم 2025/26',
        'note_ar': 'تُدار من نساء بالكامل؛ أفضل لاعبة في النهائي Sahie Laetitia',
        'dom_en': 'Ivorian champions 2025 and 2026 (back-to-back), league and cup double in 2025, and the 2023 Ivorian Cup',
        'cur_en': '2026 champions: 67-54 then 66-63 after overtime against SOA (6 and 7 June 2026), and first in the 2025/26 regular season',
        'note_en': 'Run entirely by women; Sahie Laetitia was named best player of the final',
    },
    '618': {
        'founded': ('2015', '2015'),
        'dom_ar': '6 ألقاب وطنية BASMAL من 6 نسخ مسجلة منذ 2017، آخرها 2026 (النهائي أمام Brave Hearts Girls، أفضل لاعبة Mary Shibweche)',
        'cur_ar': 'بطلة ملاوي 2026',
        'note_ar': 'رئيس النادي داود حسين؛ ينظم بطولة BRAVEHEARTS Basketball Club الدولية في ليلونغوي (من 3 إلى 5 سبتمبر 2026) بمشاركة زامبيا وزيمبابوي وكينيا وموزمبيق وجنوب أفريقيا',
        'dom_en': '6 BASMAL national titles from 6 editions recorded since 2017, the last in 2026 (final against Brave Hearts Girls, Mary Shibweche best player)',
        'cur_en': 'Malawi champions 2026',
        'note_en': 'Club president is Daoud Hussein; organises the BRAVEHEARTS Basketball Club international tournament in Lilongwe (3-5 September 2026) with Zambia, Zimbabwe, Kenya, Mozambique and South Africa',
    },
    '619': {
        'founded': ('1924', '1924'),
        'dom_ar': 'بطلة موزمبيق 2026 (الرابعة على التوالي؛ 52 مقابل 42 على Costa do Sol في المباراة الخامسة بنتيجة 3 مقابل 2، 17 سبتمبر 2026)، وبطلة 2015 و2023 و2025، وكأس السوبر 2016',
        'cont_ar': '3 ألقاب WBLA (2018، 2019، 2024)، وصيفة 2006 و2016 و2017، ثالث 2015 و2022',
        'cur_ar': 'بطلة موزمبيق 2026 (جائزة مليون متكال)؛ المدرب Nazir Salé',
        'note_ar': 'لقب 2024 جاء على حساب الأهلي في نهائي داكار؛ النادي تابع لهيئة السكك الحديدية',
        'dom_en': 'Mozambique champions 2026 (fourth in a row; 52-42 over Costa do Sol in game five for a 3-2 series, 17 September 2026), champions in 2015, 2023 and 2025, and Super Cup winners 2016',
        'cont_en': '3 WBLA titles (2018, 2019, 2024), runners-up 2006, 2016 and 2017, third in 2015 and 2022',
        'cur_en': 'Mozambique champions 2026 (one million meticais prize); coach Nazir Salé',
        'note_en': 'The 2024 title came against Al Ahly in the Dakar final; the club belongs to the national railway authority',
    },
    '620': {
        'founded': ('2023', '2023'),
        'dom_ar': 'بطلة غينيا 2026 (62 مقابل 47 على MBC في المباراة الثانية، 15 سبتمبر 2026)؛ وصيفة الدوري والكأس 2025',
        'cur_ar': 'بطلة غينيا 2026',
        'note_ar': 'الرئيسة عائشة بانغورا؛ الفريق في الدرجة الأولى التابعة للاتحاد الغيني (FGBB)؛ أول نادٍ غيني يصل إلى WBLA؛ شراكة سنة مع BNB وُقّعت 4 ديسمبر 2026',
        'dom_en': 'Guinea champions 2026 (62-47 over MBC in game two, 15 September 2026); league and cup runners-up 2025',
        'cur_en': 'Guinea champions 2026',
        'note_en': 'President is Aïcha Bangoura; the team plays in the top division of the Guinean federation (FGBB); the first Guinean club to reach the WBLA; a one-year partnership with BNB was signed on 4 December 2026',
    },
    '621': {
        'dom_ar': '21 لقب دوري كينيا (2026)، منها 11 بلا خسارة؛ 2026: بثلاث مباريات دون رد على Equity Hawks (95 مقابل 46 في المباراة الثالثة، 15 نوفمبر 2026)',
        'cont_ar': 'بطلة المنطقة الخامسة 9 مرات؛ وصيفة WBLA 2023',
        'cur_ar': 'بطلة كينيا 2026؛ المدرب Samuel Ocholla (أول موسم له)',
        'note_ar': 'تابعة لهيئة موانئ كينيا؛ ملعبها KPA Makande في مومباسا',
        'dom_en': '21 Kenyan league titles (2026), 11 of them unbeaten; 2026: a 3-0 sweep of Equity Hawks (95-46 in game three, 15 November 2026)',
        'cont_en': 'Nine-time Zone Five champions; WBLA runners-up 2023',
        'cur_en': 'Kenya champions 2026; coach Samuel Ocholla (his first season)',
        'note_en': 'Belongs to the Kenya Ports Authority; plays at the KPA Makande hall in Mombasa',
    },
    '622': {
        'founded': ('2021', '2021'),
        'dom_ar': '5 ألقاب دوري رواندا، آخرها 2026 (الثالث على التوالي)؛ كأس رواندا 2025 وكأس السوبر 2025',
        'cur_ar': 'بطلة رواندا 2026: 73 مقابل 46 في المباراة الرابعة، وبأربع مباريات دون رد على The Hoops (26 أغسطس 2026)؛ أفضل لاعبة Maiga Kadidia؛ المدربة Mukaneza Esperance',
        'note_ar': 'تابعة لمجموعة الطاقة الرواندية (REG)',
        'dom_en': '5 Rwandan league titles, the last in 2026 (third in a row); Rwandan Cup 2025 and Super Cup 2025',
        'cur_en': 'Rwanda champions 2026: 73-46 in game four, a 4-0 sweep of The Hoops (26 August 2026); Maiga Kadidia best player; coach Mukaneza Esperance',
        'note_en': 'Part of the Rwanda Energy Group (REG)',
    },
    '623': {
        'founded': ('1993', '1993'),
        'dom_ar': '4 ألقاب دوري رواندا (2013، 2017، 2019، 2023)؛ كأس رواندا 2026 وكأس السوبر 2026',
        'cur_ar': 'الثالث في دوري رواندا 2026 (خلف REG وThe Hoops)',
        'note_ar': 'مملوك وممول من وزارة الدفاع الرواندية',
        'dom_en': '4 Rwandan league titles (2013, 2017, 2019, 2023); Rwandan Cup 2026 and Super Cup 2026',
        'cur_en': 'Third in the 2026 Rwandan league, behind REG and The Hoops',
        'note_en': 'Owned and funded by the Rwandan Ministry of Defence',
    },
    '624': {
        'founded': ('1 أغسطس 1977', '1 August 1977'),
        'dom_ar': 'بطلة أنغولا 2026 (اللقب الثاني عشر للدوري؛ 49 مقابل 47 على سبورتنج في المباراة الرابعة بنتيجة 3 مقابل 1، 17 يونيو 2026)، وكأس أنغولا 2026 (السابع عشر، 70 مقابل 65 على سبورتنج، 29 مايو 2026)',
        'cont_ar': '3 ألقاب أبطال أفريقيا (2006، 2015، 2017)',
        'cur_ar': 'بطلة الدوري والكأس 2026؛ المدرب Paulo Macedo',
        'note_ar': 'تابعة للقوات المسلحة الأنغولية؛ أول لقب دوري منذ 2023',
        'dom_en': 'Angola champions 2026 (12th league title; 49-47 over Sporting in game four for a 3-1 series, 17 June 2026), and Angola Cup 2026 (17th, 70-65 over Sporting, 29 May 2026)',
        'cont_en': '3 African champions titles (2006, 2015, 2017)',
        'cur_en': 'League and cup double in 2026; coach Paulo Macedo',
        'note_en': 'Belongs to the Angolan armed forces; first league title since 2023',
    },
    '625': {
        'founded': ('1972', '1972'),
        'dom_ar': 'بطلة الكاميرون 2024 و2025 و2026 (12 فوزًا من 12 مباراة في 2026)',
        'cur_ar': 'بطلة الكاميرون 2026؛ المدربة Majolie Ange Lonteu Tsafack',
        'note_ar': 'نادي القوات المسلحة والشرطة؛ فريق الرجال لعب BAL 2021 و2022 (رابع 2022)',
        'dom_en': 'Cameroon champions 2024, 2025 and 2026 (12 wins from 12 games in 2026)',
        'cur_en': 'Cameroon champions 2026; coach Majolie Ange Lonteu Tsafack',
        'note_en': 'The armed forces and police club; its men\'s team played the BAL in 2021 and 2022 (fourth in 2022)',
    },
    '626': {
        'founded': ('2018', '2018'),
        'dom_ar': 'بطلة نيجيريا 2023 (64 مقابل 60 على Customs)، و2024، و2026 (66 مقابل 64 بعد وقت إضافي على First Bank): ثلاثة ألقاب في أربع سنوات، وموسم 2026 بلا خسارة',
        'cur_ar': 'بطلة نيجيريا 2026',
        'note_ar': 'تابعة لكنيسة Mountain of Fire and Miracles Ministries؛ تُعرف أيضًا بـFolashade Olukoya Queens؛ خرجت من نصف نهائي 2025 أمام First Bank',
        'dom_en': 'Nigeria champions 2023 (64-60 over Customs), 2024 and 2026 (66-64 after overtime over First Bank): three titles in four years and an unbeaten 2026 season',
        'cur_en': 'Nigeria champions 2026',
        'note_en': 'Belongs to the Mountain of Fire and Miracles Ministries church; also known as Folashade Olukoya Queens; lost the 2025 semi-final to First Bank',
    },
}

ROW_AR = '<tr data-wb="1"><th style="text-align:right;width:34%%">%s</th><td>%s</td></tr>'
ROW_EN = '<tr data-wb="1"><th style="text-align:left;width:34%%">%s</th><td>%s</td></tr>'
LABELS = {
    'ar': [('dom', 'الألقاب المحلية'), ('cont', 'الألقاب القارية'), ('cur', 'الموسم الحالي 2025/26')],
    'en': [('dom', 'Domestic honours'), ('cont', 'Continental honours'), ('cur', 'Current season 2025/26')],
}


def build(page_id, lang):
    d = DATA[page_id]
    rows = []
    for key, label in LABELS[lang]:
        val = d.get('%s_%s' % (key, lang))
        if not val:
            continue
        rows.append((ROW_AR if lang == 'ar' else ROW_EN) % (label, val))
    note = d.get('note_%s' % lang)
    return ''.join(rows), note


def apply(page_path, page_id, lang):
    s = io.open(page_path, encoding='utf8').read()
    if 'data-wb="1"' in s:
        return 'already'
    rows, note = build(page_id, lang)
    if not rows and not note:
        return 'nothing'
    if rows:
        i = s.find('</tbody></table>')
        if i < 0:
            return 'no-table'
        s = s[:i] + rows + s[i:]
    if DATA[page_id].get('drop_founded'):
        lab = 'سنة التأسيس' if lang == 'ar' else 'Founded'
        s = re.sub(r'<tr><th[^>]*>%s</th><td>[^<]*</td></tr>' % lab, '', s, count=1)
    # founding year, only when the page's own table does not carry one
    f = DATA[page_id].get('founded')
    if f:
        label = 'سنة التأسيس' if lang == 'ar' else 'Founded'
        # an older founded cell may carry a founder parenthetical (or Arabic text on the English
        # page): the sheet value is the plain year, so rewrite it and mark the row as ours
        year = f[0 if lang == 'ar' else 1]
        pat = re.compile(r'<tr(\s[^>]*)?><th([^>]*)>%s</th><td>[^<]*</td></tr>' % label)
        m = pat.search(s)
        if m:
            attr = m.group(1) or ''
            if 'data-wb' not in attr:
                attr += ' data-wb="1"'
            s = s[:m.start()] + '<tr%s><th%s>%s</th><td>%s</td></tr>' % (attr, m.group(2), label, year) + s[m.end():]
        if ('>%s</th>' % label) not in s:
            j = s.find('</tbody></table>')
            s = s[:j] + ((ROW_AR if lang == 'ar' else ROW_EN) % (label, f[0 if lang == 'ar' else 1])) + s[j:]
    if note:
        head = '<h3>نبذة</h3>' if lang == 'ar' else '<h3>Background</h3>'
        block = '<div data-wb="1">%s<p>%s</p><p class="dt">%s</p></div>' % (head, note, AR if lang == 'ar' else EN)
        k = s.find('<p><a class="wb-a"')
        if k < 0:
            k = s.find('</article>')
        if k < 0:
            k = s.find('<!--SHR-->')
        if k < 0:
            return 'no-anchor'
        s = s[:k] + block + s[k:]
    if not DRY:
        io.open(page_path, 'w', encoding='utf8').write(s)
    return 'ok'


n = 0
for pid in sorted(DATA):
    for lang, path in (('ar', os.path.join(ROOT, 'p', 'wbla-team-%s.html' % pid)),
                       ('en', os.path.join(ROOT, 'en', 'p', 'wbla-team-%s.html' % pid))):
        if not os.path.exists(path):
            print('MISSING', path)
            continue
        r = apply(path, pid, lang)
        print(os.path.relpath(path, ROOT), r)
        if r == 'ok':
            n += 1
print('pages written', n)
