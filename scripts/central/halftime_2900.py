"""Shows the interim score (end of Q3: 56-59; half-time was 35-44) of live match 2900 (Ittihad Alexandria 35 - 44 Al Ahly) on p/m-2900.html until a final score is in the DB. Source: EBF half-time card sent by the user 30/11/2026 20:17 (internal, not rendered). Idempotent. Usage: ROOT"""
import sqlite3,sys,re
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
sa,=c.execute("select score_a from matches where id=2900").fetchone()
p=R+'/p/m-2900.html'; s=open(p,encoding='utf8').read()
s=re.sub(r'<!--HT-->.*?<!--/HT-->','',s,flags=re.S)
if sa is None:
    b='<!--HT--><div style="margin:8px 0;padding:8px 12px;border:1px solid #1B2A41;border-radius:10px;background:#fff;font-size:15px;text-align:center"><b>نتيجة نهاية الربع الثالث:</b> الاتحاد السكندري 56 - 59 الأهلي <small style="color:#555">(المباراة لسه مستمرة)</small></div><!--/HT-->'
    s=s.replace('<div class="mco"',b+'<div class="mco"',1)
open(p,'w',encoding='utf8').write(s); print('ht', sa is None)
