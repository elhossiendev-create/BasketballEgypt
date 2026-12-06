# -*- coding: utf-8 -*-
# Official-document rules note inside the existing First Division Women block of standings.html (idempotent).
import re
p='/tmp/gm/p/standings.html'; s=open(p,encoding='utf8').read()
if '<!--FDW-RULES-->' in s: raise SystemExit
i=s.find('id="d-first-women"'); m=re.search(r'الفوز نقطتان والخسارة نقطة\.[^<]*(</[a-z]+>)',s[i:])
assert i>0 and m
note='<!--FDW-RULES--><p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:8px;padding:8px 10px;line-height:1.9;font-size:14px">نظام البطولة: 34 فريقاً في 6 مجموعات، دورين (ذهاب وإياب)، والمباريات السبت الساعة 6 مساءً. يصعد أصحاب المراكز من الأول إلى الثالث في كل مجموعة إلى الدور قبل النهائي، وأول فريقين يصعدان إلى الدوري الممتاز (ب) سيدات موسم 2027/2028.<br><small>المصدر: وثيقة بطولة الدرجة الأولى سيدات الرسمية، لجنة المسابقات، الاتحاد المصري لكرة السلة، موسم 2026/2027.</small></p>'
k=i+m.end(); s=s[:k]+note+s[k:]; open(p,'w',encoding='utf8').write(s)
