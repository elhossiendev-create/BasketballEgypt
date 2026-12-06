import re,subprocess
sql=open('/tmp/central/schema_v2.sql').read()
C={'core':'#FFE3CF','comp':'#DCE6F5','acc':'#E6F2DC','data':'#EEEEEE'}
grp={'seasons':'comp','regions':'comp','age_groups':'comp','clubs':'core','teams':'core','venues':'core','scoring_rules':'comp','tournaments':'comp','stages':'comp','groups':'comp','group_teams':'comp','users':'acc','roles':'acc','permissions':'acc','role_permissions':'acc','user_roles':'acc','matches':'core','match_history':'acc','standings':'data','audit_log':'acc','import_batches':'data','legacy_rows':'data','api_tokens':'acc'}
out='digraph G{graph[rankdir=TB,fontname="Arial",bgcolor="white",nodesep=0.45,ranksep=1.0,pad=0.3,splines=true];node[shape=plain,fontname="Arial",fontsize=10];edge[color="#666666",arrowsize=0.7,fontsize=8,fontname="Arial",dir=both,arrowtail=crow,arrowhead=tee];\n'
edges=[]
for t,body in re.findall(r'CREATE TABLE (\w+)\((.*?)\);',sql,re.S):
    body=re.sub(r"DEFAULT '[^']*'",'',body); cols=[]
    pk=re.search(r'PRIMARY KEY\(([^)]*)\)',body); pks=set(x.strip() for x in pk.group(1).split(',')) if pk else set()
    for p in re.split(r',\s*(?![^()]*\))',body):
        p=p.strip()
        if p.startswith(('PRIMARY','UNIQUE','CHECK')): continue
        w=p.split(); n=w[0]; typ=w[1] if len(w)>1 else ''
        fk=re.search(r'REFERENCES (\w+)\(',p); isp='PRIMARY KEY' in p or n in pks
        tag=' '.join(x for x in (('PK' if isp else ''),('FK' if fk else '')) if x) or ' '
        cols.append('<TR><TD ALIGN="LEFT"><B>%s</B></TD><TD ALIGN="LEFT"><FONT COLOR="#777777">%s</FONT></TD><TD><FONT COLOR="#E8590C">%s</FONT></TD></TR>'%(n,typ,tag))
        if fk: edges.append('%s -> %s [label=" %s"];'%(t,fk.group(1),n))
    out+='%s [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="%s"><TR><TD COLSPAN="3" BGCOLOR="#1B2A41"><FONT COLOR="white"><B>%s</B></FONT></TD></TR>%s</TABLE>>];\n'%(t,C[grp[t]],t,''.join(cols))
out+='\n'.join(edges)+'\n}\n'
open('/tmp/central/erd.dot','w').write(out)
subprocess.run(['dot','-Tpng','-Gdpi=90','/tmp/central/erd.dot','-o','/tmp/central/erd.png'],check=True)
