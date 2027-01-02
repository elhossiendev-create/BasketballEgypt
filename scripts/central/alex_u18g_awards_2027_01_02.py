# -*- coding: utf-8 -*-
"""جوائز نهائيات منطقة الإسكندرية ناشئات تحت ١٨ سنة ٢٠٢٦/٢٠٢٧ على صفحة البطولة.

المالك عبر Main (٢ يناير ٢٠٢٧): الجوائز الفردية تتسجل كمعلومة على صفحة البطولة، مش خبر،
وبالأسماء زي ما بعتها بالظبط. السكربت بيكتب بلوك ثابت (AWARDS) جوه صفحة البطولة بعد بلوك
البطل، وبيمسحه ويكتبه تاني لو موجود، فآمن يتنفذ كل بيلد. idempotent.

Usage: alex_u18g_awards_2027_01_02.py [ROOT] [--apply]
"""
import os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
PAGE = 'p/c-alex-u18-girls.html'
START, END = '<!--AWARDS:start-->', '<!--AWARDS:end-->'

# (الدور, اللاعبة, النادي) — الأسماء كما وصلت من المالك
AWARDS = [
    ('أفضل لاعب في النهائيات (MVP)', 'جودي محمد', 'سموحة'),
    ('أفضل مدرب', 'محمد ياسر', 'سموحة'),
    ('أفضل صانع ألعاب (Point Guard)', 'روضة أسامة', 'سبورتنج'),
    ('', 'بسملة حسام', 'سموحة'),
    ('أفضل مسدد (Shooting Guard)', 'جنى على', 'الاتحاد السكندري'),
    ('أفضل لاعب في مركز ٣ (Small Forward)', 'مايا عصام', 'سموحة'),
    ('أفضل لاعب في مركز ٤ (Power Forward)', 'فاطمة فوزى', 'سموحة'),
    ('أفضل لاعب في مركز ٥ (Center)', 'جودي محمد', 'سموحة'),
]

rows = []
for role, name, club in AWARDS:
    r = ('<td style="border-bottom:1px solid #eee;padding:7px 6px;color:#8a6d3b;width:44%%">%s</td>'
         % role if role else '<td style="border-bottom:1px solid #eee;padding:7px 6px"></td>')
    rows.append('<tr>%s<td style="border-bottom:1px solid #eee;padding:7px 6px"><b>%s</b> — %s</td></tr>'
                % (r, name, club))

BLOCK = (START +
         '<div dir="rtl" style="background:#fff;border:1px solid #E8590C;border-radius:14px;padding:14px 16px;margin:12px 0">'
         '<h2 style="margin:0 0 8px;font-size:18px;color:#1B2A41">جوائز النهائيات</h2>'
         '<table style="width:100%;border-collapse:collapse;font-size:15px"><tbody>' + ''.join(rows) + '</tbody></table>'
         '<p style="margin:8px 0 0;font-size:12px;color:#8a6d3b">الجوائز الفردية لنهائيات منطقة الإسكندرية ناشئات تحت ١٨ سنة ٢٠٢٦/٢٠٢٧.</p>'
         '</div>' + END)

path = os.path.join(ROOT, PAGE)
s = open(path, encoding='utf8').read()
orig = s

if START in s and END in s:
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), BLOCK, s, flags=re.S)
    action = 'replaced'
else:
    anchor = '<!--CHAMP:end-->'
    if anchor in s:
        s = s.replace(anchor, anchor + BLOCK, 1)
        action = 'inserted after champion banner'
    else:
        s = re.sub(r'(</h1>)', r'\1' + BLOCK, s, count=1)
        action = 'inserted after h1'

if s != orig and APPLY:
    open(path, 'w', encoding='utf8').write(s)
print('awards %s: %s (%d rows)%s' % (PAGE, action, len(AWARDS), '' if APPLY else ' [dry-run]'))
