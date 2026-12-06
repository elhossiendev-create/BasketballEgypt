import sys
R=sys.argv[1].rstrip('/')
AR=[(' | قبل النهائي: المجموعة',' | الدور الثاني: المجموعة'),('قبل نهائي دوري السوبر ناشئين تحت 16','الدور الثاني - دوري السوبر ناشئين تحت 16')]
EN=[(' | Semi-final: Group',' | Second round: Group'),(' | Semi-final',' | Second round'),('Super League semi-final (24)','Super League second round (24)')]
for f,rules in (('p/c-u16-boys.html',AR),('p/matches.html',AR),('en/p/en-c-u16-boys.html',EN),('en/p/en-matches.html',EN)):
    s=open(R+'/'+f,encoding='utf8').read();o=s
    for a,b in rules:s=s.replace(a,b)
    if s!=o:open(R+'/'+f,'w',encoding='utf8').write(s);print('changed',f)
