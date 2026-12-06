# DISABLED 2026-12-01: X and Instagram accounts are suspended; no live social accounts to link. Do not re-enable without a live account.
import sys; print("social footer disabled"); sys.exit(0)
# Add social icon links (X, Instagram, Facebook placeholder) inside .ftr2 on every page. Idempotent.
import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SVG_X="<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M18.9 2H22l-6.8 7.8L23 22h-6.3l-4.9-6.4L6.2 22H3l7.3-8.3L2 2h6.4l4.4 5.9L18.9 2Zm-1.1 18h1.7L7.3 3.8H5.5L17.8 20Z'/></svg>"
SVG_IG="<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M12 2.2c3.2 0 3.6 0 4.9.1 1.2.1 1.8.3 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.3 1 .4 2.2.1 1.3.1 1.7.1 4.9s0 3.6-.1 4.9c-.1 1.2-.3 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .3-2.2.4-1.3.1-1.7.1-4.9.1s-3.6 0-4.9-.1c-1.2-.1-1.8-.3-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.3-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.9c.1-1.2.3-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.3 2.2-.4C8.4 2.2 8.8 2.2 12 2.2Zm0 1.8c-3.1 0-3.5 0-4.8.1-1.1.1-1.5.2-1.8.3-.4.2-.7.3-1 .6-.3.3-.5.6-.6 1-.1.3-.2.7-.3 1.8-.1 1.3-.1 1.7-.1 4.8s0 3.5.1 4.8c.1 1.1.2 1.5.3 1.8.2.4.3.7.6 1 .3.3.6.5 1 .6.3.1.7.2 1.8.3 1.3.1 1.7.1 4.8.1s3.5 0 4.8-.1c1.1-.1 1.5-.2 1.8-.3.4-.2.7-.3 1-.6.3-.3.5-.6.6-1 .1-.3.2-.7.3-1.8.1-1.3.1-1.7.1-4.8s0-3.5-.1-4.8c-.1-1.1-.2-1.5-.3-1.8-.2-.4-.3-.7-.6-1-.3-.3-.6-.5-1-.6-.3-.1-.7-.2-1.8-.3-1.3-.1-1.7-.1-4.8-.1Zm0 3.1a4.9 4.9 0 1 1 0 9.8 4.9 4.9 0 0 1 0-9.8Zm0 1.8a3.1 3.1 0 1 0 0 6.2 3.1 3.1 0 0 0 0-6.2Zm5.1-2.2a1.15 1.15 0 1 1 0 2.3 1.15 1.15 0 0 1 0-2.3Z'/></svg>"
SVG_FB="<svg viewBox='0 0 24 24' width='18' height='18' fill='currentColor' aria-hidden='true'><path d='M13.5 22v-8h2.7l.4-3.1h-3.1V8.9c0-.9.3-1.5 1.6-1.5h1.6V4.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v2.3H7.6V14h2.7v8h3.2Z'/></svg>"
CSS="<style data-soc='1'>.ftr2 .soc{max-width:1000px;margin:14px auto 0;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}.ftr2 .soc a,.ftr2 .soc span{display:inline-flex;align-items:center;gap:7px;color:#FFF4E8!important;text-decoration:none;font-size:13px;font-weight:700;border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 13px;line-height:1}.ftr2 .soc a:hover{background:#E8590C;border-color:#E8590C;color:#fff!important}.ftr2 .soc span.soon{opacity:.5;cursor:default}</style>"
AR="<div class='soc' data-soc='1'><a href='https://x.com/egy_basketball' target='_blank' rel='noopener' aria-label='X'>%s</a><a href='https://www.instagram.com/egyptbasketballhub/' target='_blank' rel='noopener' aria-label='Instagram'>%s<span dir='ltr'>Instagram</span></a></div>"%(SVG_X,SVG_IG,SVG_FB)
EN="<div class='soc' data-soc='1'><a href='https://x.com/egy_basketball' target='_blank' rel='noopener' aria-label='X'>%s</a><a href='https://www.instagram.com/egyptbasketballhub/' target='_blank' rel='noopener' aria-label='Instagram'>%s<span>Instagram</span></a></div>"%(SVG_X,SVG_IG,SVG_FB)
n=0
for dp,dn,fn in os.walk(R):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if "class='ftr2'" not in s: continue
        if "data-soc='1'" in s: continue
        i=s.find("class='ftr2'"); j=s.find('</nav>',i)
        if j<0: continue
        rel=os.path.relpath(p,R); en=rel.split('/')[0] in ('en','alex-en')
        s=s[:j+6]+CSS+(EN if en else AR)+s[j+6:]
        open(p,'w',encoding='utf8').write(s); n+=1
print('social footer',n)
