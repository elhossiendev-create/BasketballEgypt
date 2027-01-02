# -*- coding: utf-8 -*-
"""تنضيف كلمات ممنوعة على الموقع (قاعدة المالك: مفيش «غير معلنة / لم تُعلن / غير متوفر / غير محدد»).

البيانات الناقصة بتتشال ببساطة، مش بتتكتب. السكربت بيستبدل الجمل المعروفة بس، idempotent.
Usage: wording_purge_2027_01_02.py [ROOT] [--apply]
"""
import os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv

PATCHES = {
    'p/beheira-u16-girls-results.html': [
        ('<b>‎غير معلنة‎</b> <small>(فاز ألعاب دمنهور، والنتيجة التفصيلية غير معلنة)</small>',
         '<b>فاز ألعاب دمنهور</b>'),
    ],
    'p/news-super-league-2026-27-start.html': [
        (' – صالة غير معلنة.', '.'),
        ('وتظل صالات مباريات المجموعة الأولى غير معلنة حتى الآن، على أن تُحدّث بيانات المباريات فور صدور التفاصيل الرسمية.',
         'وتُحدّث بيانات مباريات المجموعة الأولى فور صدور التفاصيل الرسمية.'),
        ('ولا تزال مواعيد وصالات مواجهتي الأهلي والجزيرة غير معلنة حتى الآن.',
         'مواعيد وصالات مواجهتي الأهلي والجزيرة تُضاف فور صدورها.'),
        ('ولا تزال مواعيد وصالات مباريات المجموعة الأولى غير معلنة حتى الآن.',
         'مواعيد وصالات مباريات المجموعة الأولى تُضاف فور صدورها.'),
    ],
    'p/wbla-2026-matches.html': [
        ('، وساعات البداية غير معلنة.', '.'),
    ],
}

total = 0
for rel, pairs in PATCHES.items():
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', rel)
        continue
    s = open(path, encoding='utf8').read()
    orig = s
    n = 0
    for old, new in pairs:
        if old in s:
            n += s.count(old)
            s = s.replace(old, new)
    if s != orig and APPLY:
        open(path, 'w', encoding='utf8').write(s)
    total += n
    print('%s: %d replacement(s)%s' % (rel, n, '' if APPLY else ' [dry-run]'))
print('total', total)
