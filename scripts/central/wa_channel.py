# Add the site's WhatsApp Channel link to the footer of every page + a card on the contact pages.
# Idempotent: marker data-wac='1'. Usage: python3 wa_channel.py [ROOT]
import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
WA="https://whatsapp.com/channel/0029VbEI2bnEAKWAJflsKr16"
SVG=("<svg viewBox='0 0 24 24' width='20' height='20' fill='currentColor' aria-hidden='true'>"
     "<path d='M17.5 14.4c-.3-.2-1.8-.9-2.1-1-.3-.1-.5-.2-.7.1-.2.3-.7 1-.9 1.2-.2.2-.4.2-.7.1-.3-.2-1.2-.5-2.3-1.4-.8-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6.1-.1.3-.4.5-.6.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.6-.9-2.2-.2-.5-.4-.5-.6-.5h-.5c-.2 0-.5.1-.7.4-.3.3-1 1-1 2.4 0 1.4 1 2.8 1.2 3 .2.2 1.9 3 4.6 4.1 2.2.9 2.7.8 3.2.7.5-.1 1.6-.6 1.8-1.3.2-.6.2-1.2.2-1.3-.1-.1-.2-.2-.5-.3Z'/>"
     "<path d='M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.4 1.3 4.8L2 22l5.4-1.3c1.3.7 2.9 1.1 4.6 1.1 5.5 0 10-4.5 10-10S17.5 2 12 2Zm0 18.2c-1.6 0-3-.4-4.3-1.2l-.3-.2-3.2.8.9-3.1-.2-.3A8.2 8.2 0 0 1 12 3.8c4.5 0 8.2 3.7 8.2 8.2s-3.7 8.2-8.2 8.2Z'/></svg>")
CSS=("<style data-wac='1'>.ftr2 .wac{max-width:1000px;margin:16px auto 0;text-align:center}"
     ".ftr2 .wac a{display:inline-flex;align-items:center;gap:9px;background:#25D366;color:#08301a!important;"
     "text-decoration:none;font-weight:800;font-size:15px;padding:11px 22px;border-radius:999px;line-height:1;"
     "box-shadow:0 2px 10px rgba(0,0,0,.18)}.ftr2 .wac a:hover{background:#1EBE5A;color:#04220f!important}"
     ".cd.wa a{color:#128C4B!important;font-weight:800}</style>")
AR="<div class='wac' data-wac='1'><a href='%s' target='_blank' rel='noopener' aria-label='قناة الموقع على واتساب'>%s<span>تابعنا على واتساب</span></a></div>"%(WA,SVG)
EN="<div class='wac' data-wac='1'><a href='%s' target='_blank' rel='noopener' aria-label='Follow our WhatsApp channel'>%s<span>Follow us on WhatsApp</span></a></div>"%(WA,SVG)
MAIL='<a href="mailto:egyptbasketballhub@gmail.com">egyptbasketballhub@gmail.com</a></div>'
CARD_AR=MAIL+'<div class="cd wa" data-wac="2"><b>واتساب</b><a href="%s" target="_blank" rel="noopener">قناة الموقع على واتساب</a></div>'%WA
CARD_EN=MAIL+'<div class="cd wa" data-wac="2"><b>WhatsApp</b><a href="%s" target="_blank" rel="noopener">Our WhatsApp channel</a></div>'%WA
n_foot=n_card=0
for dp,dn,fn in os.walk(R):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); rel=os.path.relpath(p,R); en=rel.split('/')[0] in ('en','alex-en')
        s=open(p,encoding='utf8').read(); o=s
        if "data-wac='1'" not in s and "</nav></div>" in s and "class='ftr2'" in s:
            i=s.find("class='ftr2'"); j=s.find("</nav></div>",i)
            if j>0:
                s=s[:j+12]+CSS+(EN if en else AR)+s[j+12:]; n_foot+=1
        if 'data-wac="2"' not in s:
            newc=CARD_EN if en else CARD_AR
            if MAIL in s:
                s=s.replace(MAIL,newc,1); n_card+=1
        if s!=o: open(p,'w',encoding='utf8').write(s)
print('footer',n_foot,'contact-cards',n_card)
