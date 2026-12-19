# -*- coding: utf-8 -*-
"""Adds a «أحدث مباراة» block (numbers only, no news links) to Raneem Elgedawy's player page,
Arabic and English, idempotently via <!--RLG--> markers. Data supplied by the owner via Main
(19 Dec 2026). Usage: raneem_latest_game.py [ROOT]"""
import sys,os,re
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
AR=('<!--RLG--><h2>أحدث مباراة</h2>'
 '<p>Cinkarna Celje ٨٣–٦٠ Brod na Savi — WABA Liga 2026/2027، الجولة السابعة، المجموعة الثانية، ١٩ ديسمبر ٢٠٢٦.</p>'
 '<p><b>٢٠ نقطة، ١٢ متابعة، ٢ تمريرة حاسمة في ٢١ دقيقة</b> (Double-Double).</p><!--/RLG-->')
EN=('<!--RLG--><h2>Latest game</h2>'
 '<p>Cinkarna Celje 83-60 Brod na Savi — WABA Liga 2026/2027, Round 7, Group B, 19 December 2026.</p>'
 '<p><b>20 points, 12 rebounds, 2 assists in 21 minutes</b> (double-double).</p><!--/RLG-->')
for path,blk in (('p/legend-raneem-elgedawy.html',AR),('en/p/en-legend-raneem-elgedawy.html',EN)):
    fp=os.path.join(ROOT,path)
    if not os.path.exists(fp): print('skip',path); continue
    s=open(fp,encoding='utf8').read()
    if '<!--RLG-->' in s:
        s=re.sub(r'<!--RLG-->.*?<!--/RLG-->',lambda m:blk,s,flags=re.S)
    else:
        i=s.find('<h2>'); s=s[:i]+blk+s[i:] if i>0 else s+blk
    open(fp,'w',encoding='utf8').write(s); print('updated',path)
