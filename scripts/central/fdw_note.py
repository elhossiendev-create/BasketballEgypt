# -*- coding: utf-8 -*-
import sys; sys.exit(0)  # disabled: page removed
# Inserts the minimal rules + official source note on the First Division Women page (idempotent).
import sys,re
p=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm')+'/p/z-ebf-first-women.html'
s=open(p,encoding='utf8').read()
if '<!--FDW-RULES-->' in s: sys.exit(0)
blk='''<!--FDW-RULES--><div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:12px 14px;margin:12px 0;line-height:1.9"><b>نظام البطولة (موسم 2026/2027)</b><ul style="margin:6px 0 0;padding-right:20px"><li>34 فريقاً في 6 مجموعات، ويلعب كل فريق دورين (ذهاب وإياب) داخل مجموعته.</li><li>الفوز بنقطتين والخسارة بنقطة.</li><li>يصعد أصحاب المراكز من الأول إلى الثالث في كل مجموعة إلى الدور قبل النهائي، ثم مرحلة تحديد المراكز من الأول إلى السادس.</li><li>يصعد أول فريقين إلى الدوري الممتاز (ب) سيدات موسم 2027/2028.</li><li>تقام المباريات الساعة السادسة مساءً، ومباريات الذهاب على ملاعب الأندية المذكورة أولاً في الجدول، والإياب على ملاعب الأندية الأخرى.</li></ul><small>المصدر: وثيقة بطولة الدرجة الأولى سيدات الرسمية، لجنة المسابقات، الاتحاد المصري لكرة السلة، موسم 2026/2027.</small></div>'''
m=re.search(r'</h1>',s)
assert m
s=s[:m.end()]+blk+s[m.end():]
open(p,'w',encoding='utf8').write(s)
