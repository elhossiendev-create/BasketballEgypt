# DISABLED 2026-12-01: X and Instagram accounts are suspended; no live social accounts to link. Do not re-enable without a live account.
import sys; print("social footer disabled"); sys.exit(0)
# Add a social strip after legacy footers (<div class='ftr'>) on pages that lack .ftr2. Idempotent.
import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
STYLE="background:#1B2A41;color:#FFF4E8;display:flex;gap:10px;justify-content:center;flex-wrap:wrap;padding:0 12px 18px;font-size:13px;font-weight:700"
PILL="display:inline-flex;align-items:center;gap:7px;color:#FFF4E8!important;text-decoration:none;border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 13px;line-height:1"
SOON=PILL+";opacity:.5"
X="<svg viewBox='0 0 24 24' width='16' height='16' fill='currentColor'><path d='M18.9 2H22l-6.8 7.8L23 22h-6.3l-4.9-6.4L6.2 22H3l7.3-8.3L2 2h6.4l4.4 5.9L18.9 2Zm-1.1 18h1.7L7.3 3.8H5.5L17.8 20Z'/></svg>"
IG="<svg viewBox='0 0 24 24' width='16' height='16' fill='currentColor' aria-hidden='true'><path d='M12 2.2c3.2 0 3.6 0 4.9.1 1.2.1 1.8.3 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.3 1 .4 2.2.1 1.3.1 1.7.1 4.9s0 3.6-.1 4.9c-.1 1.2-.3 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .3-2.2.4-1.3.1-1.7.1-4.9.1s-3.6 0-4.9-.1c-1.2-.1-1.8-.3-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.3-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.9c.1-1.2.3-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.3 2.2-.4C8.4 2.2 8.8 2.2 12 2.2Zm0 1.8c-3.1 0-3.5 0-4.8.1-1.1.1-1.5.2-1.8.3-.4.2-.7.3-1 .6-.3.3-.5.6-.6 1-.1.3-.2.7-.3 1.8-.1 1.3-.1 1.7-.1 4.8s0 3.5.1 4.8c.1 1.1.2 1.5.3 1.8.2.4.3.7.6 1 .3.3.6.5 1 .6.3.1.7.2 1.8.3 1.3.1 1.7.1 4.8.1s3.5 0 4.8-.1c1.1-.1 1.5-.2 1.8-.3.4-.2.7-.3 1-.6.3-.3.5-.6.6-1 .1-.3.2-.7.3-1.8.1-1.3.1-1.7.1-4.8s0-3.5-.1-4.8c-.1-1.1-.2-1.5-.3-1.8-.2-.4-.3-.7-.6-1-.3-.3-.6-.5-1-.6-.3-.1-.7-.2-1.8-.3-1.3-.1-1.7-.1-4.8-.1Zm0 3.1a4.9 4.9 0 1 1 0 9.8 4.9 4.9 0 0 1 0-9.8Zm0 1.8a3.1 3.1 0 1 0 0 6.2 3.1 3.1 0 0 0 0-6.2Zm5.1-2.2a1.15 1.15 0 1 1 0 2.3 1.15 1.15 0 0 1 0-2.3Z'/></svg>"
FB="<svg viewBox='0 0 24 24' width='16' height='16' fill='currentColor'><path d='M13.5 22v-8h2.7l.4-3.1h-3.1V8.9c0-.9.3-1.5 1.6-1.5h1.6V4.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v2.3H7.6V14h2.7v8h3.2Z'/></svg>"
def block(en):
    fb=("Facebook · coming soon" if en else "فيسبوك · قريباً")
    return ("<div class='soc' data-soc='2' style='%s'>"%(STYLE)
      +"<a href='https://x.com/egy_basketball' target='_blank' rel='noopener' aria-label='X' style='%s'>%s</a>"%(PILL,X)
      +"<a href='https://www.instagram.com/egyptbasketballhub/' target='_blank' rel='noopener' aria-label='Instagram' style='%s'>%s<span>Instagram</span></a>"%(PILL,IG)
      +"</div>")
n=0
for dp,dn,fn in os.walk(R):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if "data-soc=" in s or 'http-equiv="refresh"' in s: continue
        m=re.search(r"<div class='ftr'[^>]*>.*?</div>",s,flags=re.S)
        if not m: continue
        rel=os.path.relpath(p,R); en=rel.split('/')[0] in ('en','alex-en')
        s=s[:m.end()]+block(en)+s[m.end():]
        open(p,'w',encoding='utf8').write(s); n+=1
print('social strip',n)
