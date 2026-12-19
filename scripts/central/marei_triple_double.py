# -*- coding: utf-8 -*-
"""Adds the triple-double block (latest match line + «آخر أخباره») to Assem Marei's player page,
Arabic and English, idempotently via <!--MRTD--> markers. Data supplied by the owner via Main
(19 Dec 2026). Usage: marei_triple_double.py [ROOT]"""
import sys,os,re
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
AR=('<!--MRTD--><h2>أحدث مباراة</h2>'
 '<p><b>تريبل دبل:</b> ١٧ نقطة، ٢٣ متابعة، ١٠ تمريرات، ٥ استلاب — مع تشانجوون LG أمام سوان kt (١٠١–٩٠) في الدوري الكوري، السبت ١٩ ديسمبر ٢٠٢٦.</p>'
 '<p style="font-size:13px;color:#666">المصدر: بيانات المباراة الرسمية للدوري الكوري (عبر المستخدم، ١٩ ديسمبر ٢٠٢٦).</p>'
 '<h2>آخر أخباره</h2><ul>'
 '<li><a href="news-assem-marei-lg-samsung-2026-12-14.html">عاصم مرعي مع تشانجوون LG أمام سامسونج</a></li>'
 '<li><a href="news-assem-marei-lg-sk-2026-12-07.html">عاصم مرعي مع تشانجوون LG أمام SK</a></li>'
 '</ul><!--/MRTD-->')
EN=('<!--MRTD--><h2>Latest game</h2>'
 '<p><b>Triple-double:</b> 17 points, 23 rebounds, 10 assists, 5 steals for Changwon LG against Suwon kt (101-90) in the Korean League, Saturday 19 December 2026.</p>'
 '<p style="font-size:13px;color:#666">Source: official Korean League match data (via the owner, 19 December 2026).</p>'
 '<h2>Latest news</h2><ul>'
 '<li><a href="en-news-assem-marei-lg-samsung-2026-12-14.html">Assem Marei and Changwon LG against Samsung</a></li>'
 '<li><a href="en-news-assem-marei-lg-sk-2026-12-07.html">Assem Marei and Changwon LG against SK</a></li>'
 '</ul><!--/MRTD-->')
for path,blk,anchor in (('p/legend-assem-marei.html',AR,'<h2>المشاركات مع المنتخب والأندية</h2>'),
                        ('en/p/en-legend-assem-marei.html',EN,None)):
    fp=os.path.join(ROOT,path)
    if not os.path.exists(fp): print('skip',path); continue
    s=open(fp,encoding='utf8').read()
    if '<!--MRTD-->' in s:
        s=re.sub(r'<!--MRTD-->.*?<!--/MRTD-->',lambda m:blk,s,flags=re.S)
    else:
        if anchor and anchor in s: s=s.replace(anchor,blk+anchor,1)
        else:
            i=s.find('<h2>'); s=s[:i]+blk+s[i:] if i>0 else s+blk
    open(fp,'w',encoding='utf8').write(s); print('updated',path)
