# Walkover rule check: a 20-0 result means the 0 team withdrew; winner gets 2 points, withdrawing team 0 for that game.
# Run after any results/standings change. Prints mismatches (standings points vs rule). Silent count 0 = fine.
import re,glob,sys
sys.path.insert(0,'/tmp')
from wo_audit import groups_full
from wo_alex import analyse
bad=0
for f in sorted(glob.glob('/tmp/gm/p/c-*.html')+glob.glob('/tmp/gm/en/p/en-c-*.html')):
    flip=0 if '/en/' in f else 1
    for title,M,st in groups_full(f):
        if not st: continue
        wol={}
        for a,x,y,b in M:
            if flip: x,y=y,x
            if (x,y)==(20,0): wol[b]=wol.get(b,0)+1
            if (x,y)==(0,20): wol[a]=wol.get(a,0)+1
        for r in st:
            if wol.get(r[1]) and 2*int(r[3])+int(r[4])-wol[r[1]]!=int(r[8]): bad+=1; print('MISMATCH',f.split('/')[-1],title,r[1])
for f in sorted(glob.glob('alex/p/*.html')+glob.glob('alex-en/p/*.html')):
    import os; os.chdir('/tmp/gm')
    for t,n,m,wol,b in analyse(f):
        for x in b:
            if x[3]: bad+=1; print('MISMATCH',f,t,x)
print('walkover mismatches',bad)
