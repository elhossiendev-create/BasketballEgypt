# -*- coding: utf-8 -*-
# Roster pages (men's first teams of Ahly, Zamalek, Ittihad Alexandria). Only names with a named, dated published source. Imported by super_cup_page.py.
import json, html
E = html.escape
U = json.load(open('/tmp/central/ros_urls.json', encoding='utf8'))
def L(k, name, date):
    return '<a href="%s" rel="noopener" target="_blank">%s (%s)</a>' % (html.escape(U[k][0]), E(name), E(date))
UPDATED = '4 ديسمبر 2026'
# ---- Ahly ----
A_SRC = L('ahly_camp', 'الموقع الرسمي للأهلي', '4 سبتمبر 2026') + ' و' + L('ahly_zlat', 'الموقع الرسمي للأهلي', '8 سبتمبر 2026')
A_PLAYERS = [('سيف سمير', ''), ('إيهاب أمين', ''), ('عمرو الجندي', ''), ('مؤمن خيري', ''), ('إبراهيم هشام', ''), ('عصام تامر', 'مركز 4 و5'), ('آدم عفيفي', 'مركز 4'),
             ('أحمد فادي', ''), ('محمد طارق', ''), ('يوسف الغايش', ''), ('عمر طارق', ''), ('أحمد أبو العلا', ''), ('عمرو زهران', ''), ('إبراهيم زهران', ''), ('حمزة زهران', ''), ('بلال محمد', ''), ('عمر حاتم', '')]
A_POS_SRC = {'عصام تامر': 'ahly_sign', 'آدم عفيفي': 'ahly_sign'}
A_STAFF = [('لينوس جافريل', 'المدير الفني لفريق الرجال', 'ahly_return', 'الموقع الرسمي للأهلي', '16 سبتمبر 2026'),
           ('أحمد الجارحي', 'المدرب العام لفريق الرجال', 'ahly_staff', 'القاهرة 24', '1 يوليو 2026'),
           ('محمد حسني الجارحي', 'رئيس جهاز كرة السلة بالنادي', 'ahly_staff', 'القاهرة 24', '1 يوليو 2026')]
A_REPORTED = [('جاستن رايت فورمان', 'لاعب أمريكي. نشر القاهرة 24 يوم 17 سبتمبر 2026 نقلًا عن مصادر أنه وقع للأهلي، في انتظار الإعلان الرسمي.', 'a_wf', 'القاهرة 24', '17 سبتمبر 2026'),
              ('محمد ياسر', 'لاعب سبورتنج سابقًا (مركز 4 و5). نشر القاهرة 24 يوم 1 ديسمبر 2026 أنه تعاقد مع الأهلي، والإعلان الرسمي لم يصدر بعد وقت الخبر.', 'a_yasser', 'القاهرة 24', '1 ديسمبر 2026')]
# ---- Zamalek ----
Z_PLAYERS = [('عمر هشام', 'قائد الفريق الأول', 'z_omar', 'بوابة الأهرام', '5 سبتمبر 2026'),
             ('آدم موسى', '', 'z_mousa', 'كورة بلس', '14 يوليو 2026'),
             ('إسماعيل مسعود', 'مهاجم', 'z_trio', 'FilGoal', '12 نوفمبر 2026'),
             ('خالد عبد الناصر', '', 'z_trio', 'FilGoal', '12 نوفمبر 2026'),
             ('مهاب ياسر', '', 'z_nat', 'زمالك نيوز', '15 أغسطس 2026')]
Z_STAFF = [('محمد سليم', 'المدير الفني'), ('محمد سعد "ستيك"', 'المدرب العام'), ('إبراهيم أبو خضرة', 'مدرب مساعد ومطور أداء'), ('مصطفى محسن', 'مدير إداري')]
Z_STAFF_SRC = ('z_staff', 'روز اليوسف', '24 يوليو 2026')
Z_REPORTED = [('حمد فتحي', 'مركز 5. نشر القاهرة 24 يوم 3 أغسطس 2026 نقلًا عن مصادر أنه انتقل من المصرية للاتصالات، والإجراءات كانت لم تنته. لم نجد إعلانًا رسميًا ولا تأكيدًا لاحقًا.', 'z_hamad', 'القاهرة 24', '3 أغسطس 2026'),
              ('أحمد سامي', 'مركز 4. ذكر نفس الخبر أنه انضم من الجزيرة. لم نجد إعلانًا رسميًا.', 'z_hamad', 'القاهرة 24', '3 أغسطس 2026')]
# ---- Ittihad Alexandria ----
I_LIST = L('itt_list', 'FilGoal', '6 أكتوبر 2026')
I_INJ = L('itt_inj', 'المصري اليوم', '3 ديسمبر 2026')
I_PLAYERS = [
    ('علي أحمد', '', I_LIST),
    ('محمد طه', '', I_LIST),
    ('ياسر صالح', '', I_LIST + ' | ' + I_INJ),
    ('يوسف شوشة', '', I_LIST),
    ('باسم الليثي', '', I_LIST),
    ('عبد الرحمن خالد', '', I_LIST + ' | ' + I_INJ),
    ('يوسف رفعت', '', I_LIST),
    ('أحمد ياسر ريحان', 'مركز 2 و3', I_LIST + ' | ' + L('itt_rihan', 'الموقع الرسمي للاتحاد السكندري', '6 يوليو 2026')),
    ('أنس أسامة', '', I_LIST + ' | ' + I_INJ),
    ('مصطفى مكاوي', '', I_LIST),
    ('ياسين ياسر', '', I_LIST),
    ('زياد أبو العنين', '', I_LIST),
    ('مهاب رفعت', '', I_LIST),
    ('رامي مجدي', '', I_LIST),
    ('أحمد عرابي', '', I_LIST),
    ('سامي العراقي', 'مركز 4 و5', L('itt_sami', 'المصري اليوم', '30 أغسطس 2026') + ' | ' + I_INJ),
    ('مالك ياسر أبو الفتوح', 'مركز 4 و5', L('itt_malek', 'المصري اليوم', '2 سبتمبر 2026') + ' | ' + L('itt_malek_fg', 'FilGoal', '2 سبتمبر 2026')),
    ('أحمد عادل ("دولا")', '', I_INJ),
    ('فرانك ماسون', 'صانع ألعاب (مركز 1)', L('itt_frank', 'المصري اليوم', '13 أكتوبر 2026') + ' | ' + I_INJ)]
I_STAFF = [('أحمد عمر', 'المدير الفني'), ('أيمن صدقي', 'رئيس الجهاز'), ('هيثم كامل', 'المدرب العام'), ('أشرف ربيع', 'مدرب'),
           ('سامح صلاح', 'مدير إداري'), ('أحمد بسيوني', 'إداري'), ('محمد رضوان', 'طبيب'), ('أنس فهمي', 'محلل أداء'),
           ('علي فؤاد', 'أخصائي تأهيل'), ('سعد أبو اليزيد', 'مخطط أحمال'), ('علي موسى', 'مدلك')]
I_REPORTED = [('ياسين شيخو', 'صانع ألعاب سبورتنج ومنتخب مصر. قال رئيس النادي لـFilGoal يوم 27 يوليو 2026 إن النادي في مفاوضات مع سبورتنج لضمه، ولم نجد إعلان تعاقد.', 'itt_sheikho', 'FilGoal', '27 يوليو 2026')]
I_NOTE = ('ذكر تقرير المصري اليوم (3 ديسمبر 2026) اسم «مصطفى كيجو» ضمن المصابين من القوام الأساسي. لم نتحقق إن كان هذا لقبًا للاعب مصطفى مكاوي أم لاعبًا آخر، فلم نضف صفًا منفصلًا. '
          'وغادر الفريق يوسف شحاتة بقرار استغناء من النادي، المصدر: ' + L('itt_rel', 'المصري اليوم', '9 يونيو 2026') + '.')

def table(rows):
    o = '<table class="sup"><thead><tr><th>#</th><th>الاسم</th><th>المركز</th><th>رقم القميص</th><th>المصدر</th></tr></thead><tbody>'
    for i, (n, pos, srch) in enumerate(rows, 1):
        o += '<tr><td>%d</td><td>%s</td><td>%s</td><td>غير متاح</td><td>%s</td></tr>' % (i, E(n), E(pos) or 'غير متاح', srch)
    return o + '</tbody></table>'

PROF = {
 'ahly': [{'name': 'جاستن رايت فورمان', 'status': 'تقرير غير مؤكد رسميًا',
           'age': '29 سنة', 'height': '183 سم',
           'season': 'الدوري الإسباني 2025–2026 مع كاساديمونت ساراجوزا: 11.6 نقطة و1.5 تمريرة حاسمة في 14 مباراة',
           'nba': '4 مباريات مع يوتا جاز في 2019–2020',
           'src': [('https://acb.com/es/liga/jugadores/justin-wright-foreman-30005316', 'ACB (الدوري الإسباني)'),
                   ('https://www.basketball-reference.com/players/w/wrighju02.html', 'Basketball-Reference')]}],
 'zamalek': [{'name': 'بيير جاكسون', 'status': 'تقرير غير مؤكد رسميًا',
              'age': '35 سنة', 'height': '178 سم',
              'season': 'الدوري المصري 2025–2026 مع الاتحاد السكندري: 17.6 نقطة و6.0 تمريرة حاسمة و3.8 متابعة ونسبة تسديد 45.5%',
              'nba': '8 مباريات مع دالاس مافريكس في 2016–2017',
              'src': [('https://basketplayer.com/players/pierre-jackson-1', 'BasketPlayer'),
                      ('https://www.basketball-reference.com/players/j/jackspi01.html', 'Basketball-Reference')]}],
 'ittihad': [{'name': 'فرانك ماسون', 'status': '',
              'age': '32 سنة', 'height': '180 سم',
              'season': 'الدوري الفرنسي 2025–2026 مع ليموج: 11.9 نقطة و4.4 تمريرة حاسمة في 25 مباراة',
              'nba': '103 مباريات في NBA: ساكرامنتو 90، ميلووكي 9، أورلاندو 4',
              'src': [('https://www.basketball-reference.com/players/m/masonfr01.html', 'Basketball-Reference'),
                      ('https://www.basketball-reference.com/international/france-lnb-pro-a/2026_per_game.html', 'بيانات الدوري الفرنسي 2025–2026')]}],
}

def prof_block(team):
    rows = PROF.get(team) or []
    if not rows:
        return ''
    o = '<h2>أرقام المحترفين</h2><table class="sup"><thead><tr><th>اللاعب</th><th>السن</th><th>الطول</th><th>آخر موسم</th><th>NBA</th></tr></thead><tbody>'
    srcs = []
    for r in rows:
        nm = E(r['name']) + ((' <small>(%s)</small>' % E(r['status'])) if r['status'] else '')
        o += '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (nm, E(r['age']), E(r['height']), E(r['season']), E(r['nba']))
        for u, lab in r['src']:
            a = '<a href="%s" rel="noopener" target="_blank">%s</a>' % (html.escape(u), E(lab))
            if a not in srcs:
                srcs.append(a)
    o += '</tbody></table>'
    o += '<p class="src">المصادر: ' + ' | '.join(srcs) + '. أرقام الموسم حسب المصدر، والسن محسوب حتى 7 ديسمبر 2026.</p>'
    return o

LINK_A = '<a href="ahly-basketball-roster.html">قائمة لاعبي الأهلي لكرة السلة</a>'
LINK_Z = '<a href="zamalek-basketball-roster.html">قائمة لاعبي الزمالك لكرة السلة</a>'
LINK_I = '<a href="ittihad-basketball-roster.html">قائمة لاعبي الاتحاد السكندري لكرة السلة</a>'

def build(team):
    if team == 'ahly':
        nm = 'الأهلي'
        rows = [(n, p, ('القائمة: ' + A_SRC) + (' | المركز: ' + L('ahly_sign', 'الماتش', '21 يوليو 2026') if n in A_POS_SRC else '')) for n, p in A_PLAYERS]
        staff = ''.join('<li>%s: %s. المصدر: %s</li>' % (E(n), E(r), L(k, s, d)) for n, r, k, s, d in A_STAFF)
        rep = ''.join('<li><b>%s</b>: %s المصدر: %s</li>' % (E(n), E(t), L(k, s, d)) for n, t, k, s, d in A_REPORTED)
        intro = 'قائمة لاعبي الأهلي لكرة السلة (رجال) موسم 2026-2027 كما أعلنها الموقع الرسمي للنادي في معسكر الإعداد بصربيا يومي 4 و8 سبتمبر 2026. هي قائمة معسكر وليست بالضرورة القائمة المقيدة الكاملة.'
        n_ok = len(A_PLAYERS)
        missing = 'لم نجد أرقام القمصان ولا المراكز لمعظم اللاعبين، ولا قائمة رسمية محدثة بعد معسكر سبتمبر. اللاعبون الأجانب ومن تعاقد بعد المعسكر غير مؤكدين رسميًا هنا.'
        links = '<a href="al-ahly-vs-zamalek-basketball.html">مباراة الأهلي والزمالك في كأس السوبر</a> | <a href="ahly-zamalek-basketball-head-to-head.html">مواجهات الأهلي والزمالك في كرة السلة</a> | <a href="club-c1.html">صفحة الأهلي</a> | ' + LINK_Z + ' | ' + LINK_I
        note = ''
    elif team == 'zamalek':
        nm = 'الزمالك'
        rows = [(n, p, L(k, s, d)) for n, p, k, s, d in Z_PLAYERS]
        k, s, d = Z_STAFF_SRC
        staff = ''.join('<li>%s: %s.</li>' % (E(n), E(r)) for n, r in Z_STAFF) + '<li class="src">المصدر: %s</li>' % L(k, s, d)
        rep = ''.join('<li><b>%s</b>: %s المصدر: %s</li>' % (E(n), E(t), L(k, s, d)) for n, t, k, s, d in Z_REPORTED)
        intro = 'قائمة لاعبي الزمالك لكرة السلة (رجال) موسم 2026-2027: نعرض فقط اللاعبين الذين ورد اسمهم في مصدر منشور مع الفريق الأول. لم ينشر النادي ولا الاتحاد قائمة كاملة وجدناها، فالقائمة هنا جزئية.'
        n_ok = len(Z_PLAYERS)
        missing = 'لم نجد قائمة رسمية كاملة للفريق الأول ولا أرقام القمصان. المحترف الأجنبي الوحيد المذكور في التقارير هو بيير جاكسون، ولم يعلن النادي تعاقده رسميًا.'
        links = '<a href="al-ahly-vs-zamalek-basketball.html">مباراة الأهلي والزمالك في كأس السوبر</a> | <a href="ahly-zamalek-basketball-head-to-head.html">مواجهات الأهلي والزمالك في كرة السلة</a> | <a href="club-c127.html">صفحة الزمالك</a> | ' + LINK_A + ' | ' + LINK_I
        note = ''
    else:
        nm = 'الاتحاد السكندري'
        rows = I_PLAYERS
        staff = ''.join('<li>%s: %s.</li>' % (E(n), E(r)) for n, r in I_STAFF) + '<li class="src">المصدر: %s</li>' % I_LIST
        rep = ''.join('<li><b>%s</b>: %s المصدر: %s</li>' % (E(n), E(t), L(k, s, d)) for n, t, k, s, d in I_REPORTED)
        intro = 'قائمة لاعبي الاتحاد السكندري لكرة السلة (رجال) موسم 2026-2027. الأساس هو القائمة التي أعلنها المدير الفني أحمد عمر لبطولة دمشق الدولية الودية في 6 أكتوبر 2026، وأضفنا إليها الصفقات التي أعلنها النادي رسميًا والأسماء التي وردت في تقارير أحدث. النادي لم ينشر قائمة مقيدة كاملة، فالصفحة لا تدّعي أنها القائمة النهائية.'
        n_ok = len(I_PLAYERS)
        missing = 'لم نجد أرقام القمصان لأي لاعب، ولا المراكز لمعظمهم، ولا قائمة رسمية كاملة بعد سوق الانتقالات. المحترف الأجنبي المؤكد هو فرانك ماسون فقط.'
        links = '<a href="al-ahly-vs-zamalek-basketball.html">مباراة الأهلي والزمالك في كأس السوبر</a> | <a href="ahly-zamalek-basketball-head-to-head.html">مواجهات الأهلي والزمالك في كرة السلة</a> | ' + LINK_A + ' | ' + LINK_Z
        note = '<p class="src">' + I_NOTE + '</p>'
    b = '<style>.sup td,.sup th{border:1px solid #bbb;padding:4px}.sup{width:100%;border-collapse:collapse;font-size:14px}</style><div class="nw">'
    b += '<p>' + E(intro) + '</p>'
    b += '<p>عدد اللاعبين المؤكدين بمصدر: <b>%d</b>. آخر تحديث: %s.</p>' % (n_ok, UPDATED)
    b += '<h2>لاعبو %s (رجال)</h2>' % nm + table(rows) + note + prof_block(team)
    b += '<h2>الجهاز الفني</h2><ul>' + staff + '</ul>'
    b += '<h2>تقارير لم تؤكد رسميًا</h2><ul>' + rep + '</ul>'
    b += '<h2>غير متاح حاليًا</h2><p>' + E(missing) + ' لا ننشر أسماء لاعبين تحت 18 سنة. سنضيف أي اسم عند ظهور مصدر منشور له.</p>'
    b += '<p>' + links + '</p></div>'
    names = [r[0] for r in rows]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "SportsTeam", "name": nm + ' (كرة السلة رجال)', "sport": "Basketball", "athlete": [{"@type": "Person", "name": n} for n in names]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": 'كم لاعبًا مؤكدًا في قائمة %s لكرة السلة؟' % nm, "acceptedAnswer": {"@type": "Answer", "text": '%d لاعبًا بمصدر منشور حتى %s. %s' % (n_ok, UPDATED, missing)}}]}]}, ensure_ascii=False)
    return b, ld, n_ok
