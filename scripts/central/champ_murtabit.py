import sys,re,os
root=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
ST='style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;font-size:18px;text-align:center;margin:8px 0"'
TH='<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>'
TD='<td style="border:1px solid #bbb;padding:4px">%s</td>'
def tbl(h,rows):
    t='<div class="tw champ-m" style="margin:8px 0"><p style="font-weight:800;margin:4px 0">%s</p><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>'%(h[0],h[1],''.join(TH%x for x in h[2]))
    for r in rows: t+='<tr>'+''.join(TD%x for x in r)+'</tr>'
    return t+'</tbody></table></div>'
L=lambda u,n:'<a class="tl" href="%s">%s</a>'%(u,n)
AR=tbl(('الترتيب النهائي - رجال','rtl',('#','الفريق','النتيجة')),[
 ('1',L('t-ittihad-alexandria.html','الاتحاد السكندري')+' (البطل)','فاز بالنهائي 3-0'),
 ('2',L('t-al-ahly.html','الأهلي')+' (الوصيف)','خسر النهائي'),
 ('3',L('t-gezira-club.html','الجزيرة'),'فاز بالمركز الثالث'),
 ('4',L('t-smouha.html','سموحة'),'المركز الرابع')])
EN=tbl(('Final standings - Men','ltr',('#','Team','Result')),[
 ('1',L('t-ittihad-alexandria.html','Ittihad Alexandria')+' (Champion)','Won the final 3-0'),
 ('2',L('t-al-ahly.html','Al Ahly')+' (Runner-up)','Lost the final'),
 ('3',L('t-gezira-club.html','Gezira'),'Won third place'),
 ('4',L('t-smouha.html','Smouha'),'Fourth place')])
for f,sm,txt,old in [('p/standings.html','<summary>دوري المرتبط</summary>','🏆 البطل - الاتحاد السكندري',AR),('en/p/en-standings.html','<summary>Murtabit League</summary>','🏆 Champion - Ittihad Alexandria',EN)]:
    p=os.path.join(root,f); s=open(p,encoding='utf8').read()
    s=re.sub(r'<div class="champ-m"[^>]*>.*?</div>','',s,flags=re.S); s=re.sub(r'<div class="tw champ-m".*?</table></div>','',s,flags=re.S)
    if sm not in s: print(f,'no anchor'); continue
    s=s.replace(sm+'<div class="gin">',sm+'<div class="champ-m" '+ST+'>'+txt+'</div>'+old+'<div class="gin">',1)
    open(p,'w',encoding='utf8').write(s); print(f,'ok')
