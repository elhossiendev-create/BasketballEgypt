# -*- coding: utf-8 -*-
"""أسماء الصالات في الدليل بالكامل: «م.ش» تبقى «مركز شباب»، والاسم الوهمي «يُعلن لاحقاً» ميتعرضش.

طلب المالك (٣١ ديسمبر ٢٠٢٦، عن طريق Main): «م.ش.منشية التحرير» تتكتب كاملة «مركز شباب منشية التحرير»،
وراجع باقي الأسماء المختصرة، و«يُعلن لاحقاً» دي مش صالة فمتتعرضش في الدليل.

- بيوسّع الاختصارات في venues.name_ar و venue_places.name_ar (م.ش / م ش / م.ش. → مركز شباب).
- «التجمع الاول» → «التجمع الأول».
- السجل الوهمي «يُعلن لاحقاً» بيفضل في الداتابيز (ماتشات ممكن تكون مربوطة بيه) بس الدليل بيسيبه
  (courts_all_venues_2026_12_31.py بيستبعده).
Idempotent. Usage: venue_names_full_2026_12_31.py [--apply]
"""
import re, sqlite3, sys

APPLY = '--apply' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row

def full(name):
    n = name
    n = re.sub(r'(?<![\u0621-\u064A])م\.\s?ش\.?\s*', 'مركز شباب ', n)   # م.ش.  ->  مركز شباب
    n = re.sub(r'(?<![\u0621-\u064A])م\s+ش\s+', 'مركز شباب ', n)        # م ش   ->  مركز شباب
    n = re.sub(r'مركز شباب\s+-\s+', 'مركز شباب — ', n)
    n = n.replace('الاول', 'الأول')
    n = re.sub(r'\s{2,}', ' ', n).strip(' -—')
    return n

changed = 0
for tbl, col in (('venues', 'name_ar'), ('venue_places', 'name_ar')):
    for r in c.execute('select id, %s n from %s' % (col, tbl)).fetchall():
        new = full(r['n'])
        if new != r['n']:
            changed += 1
            print('  %s %d: %s -> %s' % (tbl, r['id'], r['n'], new))
            if APPLY:
                c.execute('update %s set %s=? where id=?' % (tbl, col), (new, r['id']))
if APPLY:
    c.commit()
print('renamed %d | %s' % (changed, 'applied' if APPLY else 'dry run'))
