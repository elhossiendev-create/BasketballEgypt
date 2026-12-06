import sys,re,os,glob,subprocess,html
D=sys.argv[1]; NEW=sys.argv[2]   # list of files via manifest; new dir
man=__import__('json').load(open('/tmp/central/team_manifest_%s.json'%D))
def nums(x):
    x=re.sub(r'<script.*?</script>','',x,flags=re.S)
    sc=re.findall(r'<b[^>]*>(\d+)</b> - (?:<b[^>]*>)?(\d+)',x)
    # standings: rows with 9 cells -> first numeric cells
    rows=re.findall(r'<tr>(.*?)</tr>',x,flags=re.S); st=[]
    for r in rows:
        c=[re.sub(r'<[^>]+>','',z) for z in re.findall(r'<td[^>]*>(.*?)</td>',r,flags=re.S)]
        if len(c)==9 and c[0].isdigit(): st.append(tuple(c))
    return sorted(tuple(sorted(map(int,p))) for p in sc),st
bad=0;n=0
for fn in man:
    try: old=subprocess.run(['git','-C','/tmp/gm','show','backup-before-team-v2-2026-11-29:p/'+fn],capture_output=True).stdout.decode('utf8')
    except: continue
    if not old: continue
    new=open(NEW+'/'+fn,encoding='utf8').read(); n+=1
    a,b=nums(old),nums(new)
    # old score format is '<b>x</b> - y'
    if a[1]!=b[1] or a[0]!=b[0]: bad+=1; print('DIFF',fn,len(a[0]),len(b[0]),len(a[1]),len(b[1])) if bad<6 else None
print('compared',n,'diff',bad)
