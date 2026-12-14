# -*- coding: utf-8 -*-
"""Enrich legend pages for the 16 Olympians: intro paragraph, player card, international
participation table with FIBA numbers, milestones, dated sources. Data verified 14 Dec 2026
from Olympedia athlete pages and FIBA player pages. Usage: legends_enrich_olympians.py ROOT"""
import re, json, sys, os

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ACC = '14 ديسمبر 2026'
OL = 'https://www.olympedia.org/athletes/'

def td(v): return '<td style="border:1px solid #ddd;padding:6px 10px">%s</td>' % v
def row(a, b): return '<tr>%s%s</tr>' % (td(a), td(b))
def hrow(cols): return '<tr>%s</tr>' % ''.join('<th style="border:1px solid #ddd;padding:6px 10px;background:#f3f4f6">%s</th>' % c for c in cols)
TBL = '<table style="border-collapse:collapse;margin:10px 0;font-size:15px"><tbody>%s</tbody></table>'

P = {}

P['ashraf-sedky'] = dict(
 ar='أشرف صدقي', en='Ashraf Sedky', full='Ashraf Mahmoud Hassan Sedky', orig='أشرف محمود حسن صدقى',
 born='10 مارس 1968', place='الإسكندرية', hw='196 سم / 89 كجم', club=None,
 intro='أشرف صدقي من جيل الثمانينات في كرة السلة المصرية: لعب مع المنتخب في أولمبياد سيول 1988، ثم في مونديال 1990 وبطولات أفريقيا 1989 و1993. سجل FIBA يحفظ عدد مبارياته ومعدل نقاطه في كل بطولة من هذه البطولات، وهذا الملف يجمعها مع بياناته الشخصية من Olympedia.',
 og=[('1988', 'أولمبياد سيول', '12')],
 fiba=[('1988', 'أولمبياد سيول', '6', '2.3', '0.3'), ('1989', 'بطولة أفريقيا', '6', '5.5', '-'),
       ('1990', 'مونديال الأرجنتين', '8', '4.4', '0'), ('1993', 'بطولة أفريقيا (مشاركتان في سجل FIBA)', '11', '6.4', '-')],
 miles=['لعب 31 مباراة رسمية مع المنتخب الأول في أربع بطولات كبرى بين 1988 و1993 (FIBA).',
        'أعلى معدل تهديفي له في بطولة أفريقيا 1989: 5.5 نقطة في المباراة (FIBA).'],
 src=[('Olympedia: Ashraf Sedky — الميلاد والطول والوزن ومركز أولمبياد 1988', OL + '7078'),
      ('FIBA: سجل مبارياته مع المنتخب 1988-1993', 'https://www.fiba.basketball/en/players/107089-ashraf-sedky'),
      ('ويكيبيديا الإنجليزية: Ashraf Sedky', 'https://en.wikipedia.org/wiki/Ashraf_Sedky'),
      ('ويكيبيديا الإنجليزية: 1990 FIBA World Championship — مكان البطولة (الأرجنتين)', 'https://en.wikipedia.org/wiki/1990_FIBA_World_Championship')],
)

P['fahti-mohamed-kamel'] = dict(
 ar='فتحي محمد كامل', en='Fahti Mohamed Kamel', full='Fahti Mohamed Kamel Abdulhamid', orig='فتحى محمد كامل عبدالحميد',
 born='24 أكتوبر 1952', place=None, hw='194 سم / 80 كجم', club='الزمالك',
 intro='فتحي محمد كامل لاعب زملكاوي شارك مع منتخب مصر في أولمبياد ميونخ 1972 ومونتريال 1976، وهو من الجيل الذي حمل راية المنتخب في السبعينات. أرقامه في البطولتين محفوظة في سجل FIBA، وبياناته الشخصية في Olympedia.',
 og=[('1972', 'أولمبياد ميونخ', '16'), ('1976', 'أولمبياد مونتريال', '12')],
 fiba=[('1972', 'أولمبياد ميونخ', '6', '5.2', '1.3'), ('1976', 'أولمبياد مونتريال', '1', '6.0', '5.0')],
 miles=['لعب في مركزين مختلفين في الأولمبيادين، وأعلى معدل له 5.2 نقطة و1.3 متابعة في مباراة ميونخ 1972 (FIBA).',
        'ناديه المذكور في Olympedia: الزمالك (الجيزة).'],
 src=[('Olympedia: Fahti Kamel — الميلاد والطول والوزن والنادي', OL + '6357'),
      ('FIBA: سجل مبارياته في أولمبيادي 1972 و1976', 'https://www.fiba.basketball/en/players/189947-mohamed-fathi-kamel'),
      ('ويكيبيديا الإنجليزية: Fahti Mohamed Kamel', 'https://en.wikipedia.org/wiki/Fahti_Mohamed_Kamel')],
)

P['hussain-montassir'] = dict(
 ar='حسين منتصر', en='Hussain Montassir', full='Hussain Kamal Montassir', orig='حسين كامل منتصر',
 born='2 مارس 1923', place='بني سويف', died='14 فبراير 1992 بالقاهرة', hw=None, club='الزمالك',
 intro='حسين منتصر (1923-1992) من أبناء الجيل الذهبي الأول لكرة السلة المصرية: كان في صفوف المنتخب الذي أخذ برونزية يوروباسكت 1947 في تشيكوسلوفاكيا، ثم ذهبية يوروباسكت 1949 التي استضافتها القاهرة، وذهبية دورة البحر المتوسط بالإسكندرية 1951. لعب بعدها أولمبياد لندن 1948 وهلسنكي 1952.',
 og=[('1948', 'أولمبياد لندن', '19'), ('1952', 'أولمبياد هلسنكي', '9')],
 fiba=[],
 miles=['برونزية يوروباسكت 1947 (تشيكوسلوفاكيا) وذهبية يوروباسكت 1949 (مصر) — من سجلات Olympedia.',
        'ذهبية كرة السلة في دورة البحر المتوسط الأولى بالإسكندرية 1951 (Olympedia).',
        'ناديه: الزمالك (الجيزة). توفي في القاهرة في 14 فبراير 1992 عن 68 عاما (Olympedia).'],
 src=[('Olympedia: Hussain Montassir — الميلاد والوفاة والنادي والميداليات', OL + '6687'),
      ('FIBA: صفحة اللاعب في أرشيف أولمبياد 1952', 'https://www.fiba.basketball/en/history/320-mens-olympic-basketball-tournament/2528/players/165941-husssein-montassir'),
      ('ويكيبيديا الإنجليزية: Hussain Montassir', 'https://en.wikipedia.org/wiki/Hussain_Montassir'),
      ('ويكيبيديا الإنجليزية: EuroBasket 1949 — مكان البطولة (القاهرة)', 'https://en.wikipedia.org/wiki/EuroBasket_1949')],
)

P['kamal-kamel-mohammed'] = dict(
 ar='كمال كامل محمد', en='Kamal Kamel Mohammed', full='El-Guamel Kamal Kamel Mohammed', orig='الجميل كمال كامل محمد',
 born='8 يونيو 1945', place=None, hw='196 سم / 86 كجم', club='Recreation Sporting (كما ورد في Olympedia)',
 intro='كمال كامل محمد حمل علم مصر في افتتاح أولمبياد ميونخ 1972، ولعب في البطولة نفسها مع المنتخب الذي أنهى المنافسات في المركز 16. بياناته الشخصية وأرقامه محفوظة في Olympedia وسجل FIBA.',
 og=[('1972', 'أولمبياد ميونخ', '16')],
 fiba=[('1972', 'أولمبياد ميونخ', '7', '3.1', '1.4')],
 miles=['حامل علم مصر في افتتاح أولمبياد ميونخ 1972 (Olympedia).',
        '7 مباريات في البطولة بمعدل 3.1 نقطة و1.4 متابعة في المباراة (FIBA).'],
 src=[('Olympedia: Kamal Kamel Mohammed — حمل العلم والميلاد والطول', OL + '6358'),
      ('FIBA: سجل مبارياته في أولمبياد 1972', 'https://www.fiba.basketball/en/players/189966-mohammed-kemal-kamel'),
      ('ويكيبيديا الإنجليزية: Kamal Kamel Mohammed', 'https://en.wikipedia.org/wiki/Kamal_Kamel_Mohammed')],
)

P['mohamed-hamdi-osman'] = dict(
 ar='محمد حمدي عثمان', en='Mohamed Hamdi Osman', full='Mohamed Hamdi Osman Ahmed', orig='محمد حمدي عثمان احمد',
 born='17 يونيو 1954', place='فاقوس، الشرقية', hw='190 سم / 78 كجم', club='الزمالك',
 intro='محمد حمدي عثمان من مواليد فاقوس بالشرقية، ولعب للزمالك ثم اختير ضمن منتخب مصر في أولمبياد مونتريال 1976، حيث أنهت مصر البطولة في المركز 12.',
 og=[('1976', 'أولمبياد مونتريال', '12')],
 fiba=[('1976', 'أولمبياد مونتريال', '1', '2.0', '2.0')],
 miles=['مشاركة أولمبية واحدة مع المنتخب في مونتريال 1976 (Olympedia وFIBA).'],
 src=[('Olympedia: Hamdi Osman — الميلاد ومكان الميلاد والنادي', OL + '6063'),
      ('FIBA: سجل مبارياته في أولمبياد 1976', 'https://www.fiba.basketball/en/players/189954-mohammed-hamdi-osman'),
      ('ويكيبيديا الإنجليزية: Mohamed Hamdi Osman', 'https://en.wikipedia.org/wiki/Mohamed_Hamdi_Osman')],
)

P['sayed-tewfik-el-sayed'] = dict(
 ar='سيد توفيق السيد', en='Sayed Tewfik El-Sayed', full='Sayed Tewfik El-Sayed', orig=None,
 born='30 أغسطس 1942', place=None, hw='180 سم / 74 كجم', club='الجزيرة (Guezira Sporting)',
 intro='سيد توفيق السيد لاعب الجزيرة، كان ضمن قائمة منتخب مصر في أولمبياد ميونخ 1972 التي أنهت البطولة في المركز 16. بياناته محفوظة في Olympedia وصفحة اللاعب في أرشيف FIBA.',
 og=[('1972', 'أولمبياد ميونخ', '16')],
 fiba=[],
 miles=['ناديه المذكور في Olympedia: الجزيرة (Guezira Sporting).'],
 src=[('Olympedia: Sayed Tewfik El-Sayed — الميلاد والطول والنادي', OL + '7213'),
      ('FIBA: صفحة اللاعب في أرشيف أولمبياد 1972', 'https://www.fiba.basketball/en/history/320-mens-olympic-basketball-tournament/2534/players/189961-el-sayed-tewfiq'),
      ('ويكيبيديا الإنجليزية: Sayed Tewfik El-Sayed', 'https://en.wikipedia.org/wiki/Sayed_Tewfik_El-Sayed')],
)

P['mohamed-essam-khaled'] = dict(
 ar='محمد عصام خالد', en='Mohamed Essam Khaled', full='Mohamed Essam Khaled', orig=None,
 born='11 يناير 1951', place=None, hw='190 سم / 78 كجم', club='National Sporting (كما ورد في Olympedia)',
 intro='محمد عصام خالد لعب مع منتخب مصر في أولمبيادَي ميونخ 1972 ومونتريال 1976، وكان من أكثر لاعبي المنتخب مشاركة في ميونخ حيث خاض 7 مباريات بمعدل 6.9 نقطة في المباراة.',
 og=[('1972', 'أولمبياد ميونخ', '16'), ('1976', 'أولمبياد مونتريال', '12')],
 fiba=[('1972', 'أولمبياد ميونخ', '7', '6.9', '1.7'), ('1976', 'أولمبياد مونتريال', '1', '16.0', '3.0')],
 miles=['7 مباريات في ميونخ 1972 بمعدل 6.9 نقطة و1.7 متابعة في المباراة (FIBA).',
        'في مونتريال 1976 سجل 16 نقطة في المباراة الوحيدة التي خاضها حسب سجل FIBA.'],
 src=[('Olympedia: Essam Khaled — الميلاد والطول والنادي', OL + '6391'),
      ('FIBA: سجل مبارياته في أولمبيادي 1972 و1976', 'https://www.fiba.basketball/en/players/189945-mohammed-essam-khaled'),
      ('ويكيبيديا الإنجليزية: Mohamed Essam Khaled', 'https://en.wikipedia.org/wiki/Mohamed_Essam_Khaled')],
)

P['robert-makzoumi'] = dict(
 ar='روبرت مخزومي', en='Robert Makzoumi', full='Robert Makzoumi', orig=None,
 born='1918', place='القاهرة', hw=None, club=None,
 intro='روبرت مخزومي من مواليد القاهرة 1918، ولعب مع منتخب مصر في أولمبياد لندن 1948 حيث أنهت مصر البطولة في المركز 19. المعلومات المنشورة عنه قليلة، وهذا الملف يثبت ما ورد في المصادر فقط.',
 og=[('1948', 'أولمبياد لندن', '19')],
 fiba=[],
 miles=['مشاركة أولمبية واحدة: لندن 1948 (Olympedia).'],
 src=[('Olympedia: Robert Makzoumi — الميلاد ومكان الميلاد', OL + '6575'),
      ('FIBA: صفحة اللاعب في أرشيف أولمبياد 1948', 'https://www.fiba.basketball/en/history/320-mens-olympic-basketball-tournament/2528/players/193090-robert-makzoume'),
      ('ويكيبيديا الإنجليزية: Robert Makzoumi', 'https://en.wikipedia.org/wiki/Robert_Makzoumi')],
)

P['awad-abdel-nabi'] = dict(
 ar='عوض عبد النبي عوض', en='Awad Abdel Nabi', full='Awad Abdel Nabi', orig=None,
 born='9 مايو 1953', place=None, hw='198 سم / 80 كجم', club='National Sporting (كما ورد في Olympedia)',
 intro='عوض عبد النبي عوض من أبرز أسماء جيل السبعينات: لعب أولمبياد ميونخ 1972 ومونتريال 1976، وكان أفضل تهديفه في مونتريال حيث سجل 22 نقطة في المباراة الوحيدة التي خاضها حسب سجل FIBA.',
 og=[('1972', 'أولمبياد ميونخ', '16'), ('1976', 'أولمبياد مونتريال', '12')],
 fiba=[('1972', 'أولمبياد ميونخ', '7', '8.1', '5.0'), ('1976', 'أولمبياد مونتريال', '1', '22.0', '8.0')],
 miles=['7 مباريات في ميونخ 1972 بمعدل 8.1 نقطة و5 متابعات في المباراة (FIBA).',
        '22 نقطة و8 متابعات في مباراة مونتريال 1976 حسب سجل FIBA.'],
 src=[('Olympedia: Awad Abdel Nabi — الميلاد والطول والنادي', OL + '5649'),
      ('FIBA: سجل مبارياته في أولمبيادي 1972 و1976', 'https://www.fiba.basketball/en/players/189955-awadh-abdelnabi'),
      ('ويكيبيديا الإنجليزية: Awad Abdel Nabi', 'https://en.wikipedia.org/wiki/Awad_Abdel_Nabi')],
)

P['essameldin-abou-el-nein'] = dict(
 ar='عصام أبو العينين', en='Essameldin Abou El-Nein', full='Essameldin Abou El-Nein', orig=None,
 born='27 أغسطس 1954', place='بورسعيد', hw='205 سم / 102 كجم', club='الاتحاد السكندري',
 intro='عصام أبو العينين من مواليد بورسعيد، وطولُه 205 سم جعله من أطول لاعبي جيله في مصر. لعب للاتحاد السكندري وشارك مع المنتخب في أولمبياد لوس أنجلوس 1984.',
 og=[('1984', 'أولمبياد لوس أنجلوس', '12')],
 fiba=[('1984', 'أولمبياد لوس أنجلوس', '4', '0.5', '1.3')],
 miles=['أطول قامة في هذا الملف: 205 سم (Olympedia).',
        'ناديه المذكور في Olympedia: الاتحاد السكندري.'],
 src=[('Olympedia: Essam Abou El-Nein — الميلاد والطول والنادي', OL + '5573'),
      ('FIBA: سجل مبارياته في أولمبياد 1984', 'https://www.fiba.basketball/en/players/190380-aboulenein-essameldin'),
      ('ويكيبيديا الإنجليزية: Essameldin Abou El-Nein', 'https://en.wikipedia.org/wiki/Essameldin_Abou_El-Nein')],
)

P['hany-moussa'] = dict(
 ar='هاني موسى', en='Hany Moussa', full='Hany Moussa', orig=None,
 born='19 يونيو 1966', place='القاهرة', hw='195 سم / 98 كجم', club='الأهلي',
 intro='هاني موسى لاعب الأهلي، مثّل مصر في أولمبياد سيول 1988 وكان من أعلى لاعبي المنتخب تهديفا في البطولة بمعدل 9.3 نقطة في المباراة. بعدها لعب بطولة أفريقيا 1989 ومونديال 1994.',
 og=[('1988', 'أولمبياد سيول', '12')],
 fiba=[('1988', 'أولمبياد سيول', '7', '9.3', '3.9'), ('1989', 'بطولة أفريقيا', '6', '7.2', '-'),
       ('1994', 'مونديال كندا', '8', '6.3', '2.8')],
 miles=['9.3 نقطة و3.9 متابعة في المباراة في أولمبياد سيول 1988 (FIBA).',
        '21 مباراة رسمية مع المنتخب في ثلاث بطولات بين 1988 و1994 (FIBA).'],
 src=[('Olympedia: Hany Moussa — الميلاد والطول والنادي', OL + '6704'),
      ('FIBA: سجل مبارياته مع المنتخب 1988-1994', 'https://www.fiba.basketball/en/players/107088-hany-moussa'),
      ('ويكيبيديا الإنجليزية: Hany Moussa', 'https://en.wikipedia.org/wiki/Hany_Moussa'),
      ('ويكيبيديا الإنجليزية: 1994 FIBA World Championship — مكان البطولة (كندا)', 'https://en.wikipedia.org/wiki/1994_FIBA_World_Championship')],
)

P['raymond-sabounghi'] = dict(
 ar='ريمون صابونجي', en='Raymond Sabounghi', full='Raymond Fehmi Sabounghi', orig=None,
 born='23 أكتوبر 1931', place='الإسكندرية', hw=None, club=None,
 intro='ريمون صابونجي من مواليد الإسكندرية 1931، وكان في صفوف المنتخب الذي أخذ ذهبية كرة السلة في دورة البحر المتوسط بالإسكندرية 1951، ثم لعب أولمبياد هلسنكي 1952 ويوروباسكت 1953 بمعدل 9.6 نقطة في المباراة.',
 og=[('1952', 'أولمبياد هلسنكي', '9')],
 fiba=[('1952', 'أولمبياد هلسنكي', '6', '2.7', '-'), ('1953', 'يوروباسكت (موسكو)', '9', '9.6', '-')],
 miles=['ذهبية كرة السلة في دورة البحر المتوسط 1951 بالإسكندرية (Olympedia).',
        '9.6 نقطة في المباراة في يوروباسكت 1953، أعلى من معدله الأولمبي (FIBA).'],
 src=[('Olympedia: Raymond Sabounghi — الميلاد والميداليات', OL + '7012'),
      ('FIBA: سجل مبارياته في 1952 و1953', 'https://www.fiba.basketball/en/players/165958-raymond-fehmi-sabounghi'),
      ('ويكيبيديا الإنجليزية: Raymond Sabounghi', 'https://en.wikipedia.org/wiki/Raymond_Sabounghi'),
      ('ويكيبيديا الإنجليزية: EuroBasket 1953 — مكان البطولة (موسكو)', 'https://en.wikipedia.org/wiki/EuroBasket_1953')],
)

P['ismail-selim-mohamed'] = dict(
 ar='إسماعيل محمد سليم', en='Ismail Selim Mohamed', full='Ismail Selim Mohamed', orig=None,
 born='8 أكتوبر 1944', place=None, hw='178 سم / 70 كجم', club='الزمالك',
 intro='إسماعيل محمد سليم لاعب الزمالك، شارك مع منتخب مصر في أولمبياد ميونخ 1972 ومونتريال 1976، وخاض في ميونخ 7 مباريات بمعدل 5.9 نقطة في المباراة.',
 og=[('1972', 'أولمبياد ميونخ', '16'), ('1976', 'أولمبياد مونتريال', '12')],
 fiba=[('1972', 'أولمبياد ميونخ', '7', '5.9', '1.0')],
 miles=['7 مباريات في ميونخ 1972 بمعدل 5.9 نقطة في المباراة (FIBA).'],
 src=[('Olympedia: Ismail Selim — الميلاد والطول والنادي', OL + '7080'),
      ('FIBA: سجل مبارياته في أولمبياد 1972', 'https://www.fiba.basketball/en/players/189963-ismail-mohammed-selim'),
      ('ويكيبيديا الإنجليزية: Ismail Selim Mohamed', 'https://en.wikipedia.org/wiki/Ismail_Selim_Mohamed')],
)

P['el-sayed-abdel-hamid-mobarak'] = dict(
 ar='السيد عبد الحميد مبارك', en='El-Sayed Abdel Hamid Mobarak', full='El-Sayed Abdel Hamid Mobarak', orig=None,
 born='17 أبريل 1947', place='الإسكندرية', hw='189 سم / 85 كجم', club='الزمالك',
 intro='السيد عبد الحميد مبارك من مواليد الإسكندرية، ولعب للزمالك وشارك مع منتخب مصر في أولمبياد ميونخ 1972 التي أنهت فيها مصر البطولة في المركز 16.',
 og=[('1972', 'أولمبياد ميونخ', '16')],
 fiba=[],
 miles=['ناديه المذكور في Olympedia: الزمالك.'],
 src=[('Olympedia: El-Sayed Mobarak — الميلاد ومكان الميلاد والنادي', OL + '6680'),
      ('ويكيبيديا الإنجليزية: El-Sayed Abdel Hamid Mobarak', 'https://en.wikipedia.org/wiki/El-Sayed_Abdel_Hamid_Mobarak')],
)

P['abdel-hadi-el-gazzar'] = dict(
 ar='عبد الهادي الجزار', en='Abdel Hadi El-Gazzar', full='Abdel Hadi El-Gazzar', orig=None,
 born='16 يوليو 1960', place=None, hw='194 سم / 80 كجم', club=None,
 intro='عبد الهادي الجزار لاعب كرة سلة مصري شارك مع منتخب مصر في أولمبياد لوس أنجلوس 1984، وأنهت مصر البطولة في المركز 12. المصادر المنشورة عنه قليلة، وهذا الملف يجمع ما ثبت منها.',
 og=[('1984', 'أولمبياد لوس أنجلوس', '12')],
 fiba=[],
 miles=['مشاركة أولمبية واحدة: لوس أنجلوس 1984 (Olympedia).'],
 src=[('Olympedia: Abdel Hadi El-Gazzar — الميلاد والطول', OL + '6057'),
      ('ويكيبيديا العربية: عبد الهادي الجزار (لاعب كرة سلة مصري)', 'https://ar.wikipedia.org/wiki/%D8%B9%D8%A8%D8%AF_%D8%A7%D9%84%D9%87%D8%A7%D8%AF%D9%8A_%D8%A7%D9%84%D8%AC%D8%B2%D8%A7%D8%B1_(%D9%84%D8%A7%D8%B9%D8%A8_%D9%83%D8%B1%D8%A9_%D8%B3%D9%84%D8%A9_%D9%85%D8%B5%D8%B1%D9%8A)')],
)

P['abdel-kader-rabieh'] = dict(
 ar='عبد القادر ربيعة', en='Abdel Kader Rabieh', full='Abdel Kader Rabieh', orig=None,
 born='7 يوليو 1958', place='كفر عراش، الشرقية', hw='205 سم / 85 كجم', club=None,
 intro='عبد القادر ربيعة من مواليد كفر عراش بالشرقية، وطولُه 205 سم جعله من أطول لاعبي المنتخب المصري في الثمانينات. شارك في أولمبياد لوس أنجلوس 1984 التي أنهت فيها مصر البطولة في المركز 12.',
 og=[('1984', 'أولمبياد لوس أنجلوس', '12')],
 fiba=[],
 miles=['205 سم، وهو نفس طول عصام أبو العينين، أطول قامتين في هذا الملف (Olympedia).'],
 src=[('Olympedia: Abdel Kader Rabieh — الميلاد ومكان الميلاد والطول', OL + '6909'),
      ('ويكيبيديا العربية: عبد القادر ربيعة', 'https://ar.wikipedia.org/wiki/%D8%B9%D8%A8%D8%AF_%D8%A7%D9%84%D9%82%D8%A7%D8%AF%D8%B1_%D8%B1%D8%A8%D9%8A%D8%B9%D8%A9')],
)

def A(lbl, url): return '<a href="%s" rel="noopener" target="_blank">%s</a>' % (url, lbl)

def build(slug, d):
    f = os.path.join(ROOT, 'p', 'legend-%s.html' % slug)
    s = open(f, encoding='utf8').read()
    m = re.search(r'EBA-\d+', s)
    code = m.group(0) if m else 'EBA'
    card = [row('الاسم الكامل', d['full'] + (' — ' + d['orig'] if d.get('orig') else '')),
            row('الاسم بالإنجليزية', d['en']),
            row('الميلاد', d['born'] + (' — ' + d['place'] if d.get('place') else '') + ' (Olympedia)')]
    if d.get('died'): card.append(row('الوفاة', d['died'] + ' (Olympedia)'))
    if d.get('hw'): card.append(row('الطول والوزن', d['hw'] + ' (Olympedia)'))
    if d.get('club'): card.append(row('النادي', d['club'] if 'Olympedia' in d['club'] else d['club'] + ' (Olympedia)'))
    html = ['<div class="nw">', '<p><b>أرشيف كرة السلة المصرية %s</b></p>' % code,
            '<p>%s</p>' % d['intro'],
            '<h2>بطاقة اللاعب</h2>', TBL % ''.join(card)]
    if d['fiba'] or d['og']:
        rows = [hrow(['السنة', 'البطولة', 'مباريات', 'نقاط/مباراة', 'متابعات/مباراة'])]
        seen = set()
        for y, ev, gp, ppg, rpg in d['fiba']:
            rows.append('<tr>%s%s%s%s%s</tr>' % (td(y), td(ev), td(gp), td(ppg), td(rpg)))
            seen.add((y, ev))
        for y, ev, pos in d['og']:
            if any(k[0] == y for k in seen): continue
            rows.append('<tr>%s%s%s%s%s</tr>' % (td(y), td(ev), td('-'), td('-'), td('-') + ''))
        html += ['<h2>المشاركات الدولية</h2>', TBL % ''.join(rows),
                 '<p style="font-size:13px;color:#6b7280">الأرقام من سجل FIBA للاعب؛ المركز النهائي للمنتخب من Olympedia. الشرطة تعني أن المصدر لا ينشر رقما.</p>']
    if d['og']:
        html += ['<h2>المركز النهائي مع المنتخب</h2><ul>' +
                 ''.join('<li>%s: المركز %s (Olympedia)</li>' % (ev, pos) for y, ev, pos in d['og']) + '</ul>']
    if d['miles']:
        html += ['<h2>أبرز المحطات</h2><ul>' + ''.join('<li>%s</li>' % x for x in d['miles']) + '</ul>']
    html += ['<h2>المصادر</h2><ul>' + ''.join('<li>%s</li>' % A(lbl, url) for lbl, url in d['src']) + '</ul>',
             '<p style="font-size:13px;color:#6b7280">كل المصادر اطّلع عليها في %s.</p>' % ACC,
             '<p><b>الملف مفتوح للاستكمال.</b> أي معلومة موثقة بمصدر منشور نضيفها هنا. للتصحيح أو الإضافة: <a href="contact.html">تواصل معنا</a>.</p>',
             '<p><a href="legends.html">← كل ملفات أساطير كرة السلة المصرية</a></p>',
             '<p class="dt">آخر تحديث: %s · إعداد: الحسين محمود محمد</p>' % ACC, '</div>']
    body = ''.join(html)

    i = s.find('<div class="nw">')
    j = s.find('<div class="nsh">', i)
    if i < 0 or j < 0:
        print('SKIP body markers', slug); return False
    s = s[:i] + body + s[j:]

    title = '%s — أسطورة كرة السلة المصرية | Egy Basketball' % d['ar']
    desc = '%s (%s): %s. %s' % (d['ar'], d['en'],
        '، '.join('%s %s' % (ev, ('المركز ' + pos if pos else '')) for y, ev, pos in d['og']).replace('المركز  ', 'المركز '),
        ('الطول ' + d['hw'] + '. ' if d.get('hw') else '') + 'ملف موثق بمصادر منشورة.')
    desc = re.sub(r'\s+', ' ', desc)[:300]
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + desc.replace('"', '&quot;') + m.group(2), s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc.replace('"', '&quot;') + m.group(2), s, count=1)
    s = re.sub(r'(name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + desc.replace('"', '&quot;') + m.group(2), s, count=1)

    # Article JSON-LD: refresh headline/description and attach a Person
    def fix_ld(mo):
        try:
            o = json.loads(mo.group(1))
        except Exception:
            return mo.group(0)
        if o.get('@type') == 'Article':
            o['headline'] = title
            o['description'] = desc
            person = {'@type': 'Person', 'name': d['full'], 'alternateName': d['ar'],
                      'url': 'https://egybasketball.com/p/legend-%s.html' % slug, 'nationality': 'EGY',
                      'jobTitle': 'لاعب كرة سلة'}
            bd = re.search(r'(\d{4})', d['born'])
            if bd: person['birthDate'] = bd.group(1)
            if d.get('place'): person['birthPlace'] = {'@type': 'Place', 'name': d['place']}
            if d.get('hw'):
                hm = re.match(r'(\d+)', d['hw'])
                if hm: person['height'] = {'@type': 'QuantitativeValue', 'value': int(hm.group(1)), 'unitCode': 'CMT'}
            o['about'] = person
        return '<script type=\'application/ld+json\'>%s</script>' % json.dumps(o, ensure_ascii=False)
    s = re.sub(r"<script type='application/ld\+json'>(.*?)</script>", fix_ld, s, flags=re.S)
    open(f, 'w', encoding='utf8').write(s)
    return True

n = 0
for slug, d in P.items():
    if build(slug, d): n += 1
print('enriched', n, 'of', len(P))
