# -*- coding: utf-8 -*-
"""Remove the Dakahlia-committee source note wrongly shown on Cairo (c-*.html) and Gharbia-free pages. Idempotent."""
import glob,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
N='<p style="color:#666;font-size:13px">النتائج والترتيب وفق السجل الرسمي للجنة مسابقات منطقة الدقهلية ودمياط.</p>'
n=0
for f in glob.glob(R+'/p/c-u*.html'):
    s=open(f,encoding='utf8').read()
    if N in s: open(f,'w',encoding='utf8').write(s.replace(N,'')); n+=1
print('cairo wrong notes removed',n)
