# Walkover rule: a 20-0 result means the 0 team withdrew. Adds the walkover label where missing.
import re,glob,os
R='/tmp/gm/'
SP=r'(<span[^>]*>(?:20 - 0|0 - 20)</span>)'
n1=n2=n3=0; other=[]
for f in glob.glob(R+'**/*.html',recursive=True):
    rel=os.path.relpath(f,R); en=rel.startswith('en/') or rel.startswith('alex-en/')
    s=open(f,encoding='utf8').read(); o=s
    W,L=(('Win (walkover)','Loss (walkover)') if en else ('فوز بالانسحاب','خسارة بالانسحاب'))
    s=re.sub(SP+r'<br><small>(فوز|Win)</small>',lambda m:m.group(1)+'<br><small>%s</small>'%W,s)
    s=re.sub(SP+r'<br><small>(خسارة|Loss)</small>',lambda m:m.group(1)+'<br><small>%s</small>'%L,s)
    lab='(walkover)' if en else '(فوز بالانسحاب)'
    s=re.sub(SP+r'(</td>)',lambda m:m.group(1)+' <small>%s</small>'%lab+m.group(2),s)
    if s!=o:
        open(f,'w',encoding='utf8').write(s)
    for m in re.finditer(SP+r'(.{0,40})',s):
        if not m.group(2).startswith(('<br><small>Win (w','<br><small>Loss (w','<br><small>فوز بالانسحاب','<br><small>خسارة بالانسحاب',' <small>(')): other.append((rel,m.group(2)))
print('files changed',sum(1 for _ in []) , 'unlabelled left',len(other)); print(other[:10])
