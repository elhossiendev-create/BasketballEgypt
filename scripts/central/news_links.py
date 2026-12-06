# PERMANENT RULE (user, 2026-11-30): every news article auto-links mentioned teams, coaches
# and clubs to their pages. Link map is built from the DB (coaches with profile pages) and from
# the h1 of existing club-*.html / t-*.html pages (a link is only ever made to a file that exists).
# First occurrence per article, longest phrase first, never inside tags or existing anchors.
import re,sqlite3,os
DB='/tmp/central/multi_v3.db'
_MAP={}
def build(root):
    if _MAP: return _MAP
    P=root.rstrip('/')+'/p/'
    c=sqlite3.connect(DB)
    for nm,sl in c.execute("select name,profile_slug from coaches where profile_slug is not null"):
        if sl and os.path.exists(P+sl):
            _MAP[nm]=sl; _MAP['كابتن '+nm]=sl
    c.close()
    for f in os.listdir(P):
        if not (f.startswith(('club-','t-')) and f.endswith('.html')): continue
        try: s=open(P+f,encoding='utf8').read()
        except Exception: continue
        m=re.search(r"<h1[^>]*>(.*?)</h1>",s,re.S)
        if not m: continue
        nm=re.sub(r'<[^>]+>','',m.group(1)).strip()
        if not nm: continue
        # single-word names are ambiguous in prose (القاهرة=region, الشمس=sun...):
        # teams link only when multi-word; clubs also via the explicit 'نادي X' phrasing
        if ' ' in nm: _MAP.setdefault(nm,f)
        if f.startswith('club-'): _MAP.setdefault('نادي '+nm,f)
    # factual aliases for phrasing used in articles (add as needed, one per line, with reason)
    _MAP.setdefault('فريقنا تحت 16 سنه (أولاد)','t-el-sekka-el-hadid-el-sekka-el-hadid-u16-boys.html')  # sekka u16 super article
    return _MAP
def linkify(h,root='/tmp/gm'):
    M=build(root)
    for ph in sorted(M,key=len,reverse=True):
        t=M[ph]
        if not (t.startswith('t-') or t.startswith('club-') or t.startswith('coach')): continue
        parts=re.split(r'(<[^>]+>)',h)
        done=False; ina=False; out=[]
        for seg in parts:
            if seg.startswith('<'):
                if seg.startswith('<a '): ina=True
                elif seg.startswith('</a'): ina=False
                out.append(seg); continue
            if not done and not ina and ph in seg:
                seg=seg.replace(ph,'<a href="%s" style="color:#E8590C;font-weight:700">%s</a>'%(t,ph),1); done=True
            out.append(seg)
        h=''.join(out)
    return h

# share buttons (WhatsApp + copy link) for news cards and article pages, AR + EN
SHARE_CSS=('.nsh{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}'
'.nsh a,.nsh button{display:inline-block;background:#FFF4E8;border:1px solid #E8590C;color:#1B2A41;'
'border-radius:16px;padding:2px 12px;font-size:12px;font-weight:700;text-decoration:none;cursor:pointer;font-family:inherit;line-height:1.8}')
SHARE_JS=("<script>if(!window.__nsh){window.__nsh=1;document.addEventListener('click',function(e){"
"var b=e.target.closest('.nsh .cp');if(!b)return;"
"var t=(b.dataset.t?b.dataset.t+'\\n':'')+b.dataset.u;"
"function ok(){var o=b.dataset.l;b.textContent=b.dataset.ok;setTimeout(function(){b.textContent=o},1800)}"
"function fb(){var x=document.createElement('textarea');x.value=t;document.body.appendChild(x);x.select();"
"try{document.execCommand('copy')}catch(_){}x.remove();ok()}"
"if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,fb)}else{fb()}})}</script>")

# Whole news card opens its article (owner 2026-11-30 "فين اللينكات"); share row stays clickable above it.
STRETCH='<style data-ng="4">.nw h3{font-size:15px;margin:4px 0;line-height:1.5}.nw p{font-size:13px;margin:4px 0}.nw small{font-size:12px}.news .nw{position:relative}.news .nw h3 a::after{content:"";position:absolute;inset:0}.news .nw .nsh{position:relative;z-index:2}.nl li{position:relative}.nl li>a::after{content:"";position:absolute;inset:0}.nl li .nsh{position:relative;z-index:2}.news .nw h3 a{color:#E8590C!important;text-decoration:underline!important;text-underline-offset:3px}.news .nw h3 a:hover{color:#1B2A41!important}.nl li>a{color:#E8590C!important;text-decoration:underline!important;text-underline-offset:2px}.nl li>a:hover{color:#1B2A41!important}</style>'
def share_row(url,text,lang='ar'):
    # Universal share row (owner rule 2026-11-30): WhatsApp, Facebook, X, Telegram, copy link.
    import urllib.parse,html as _h
    q=urllib.parse.quote
    wa='https://wa.me/?text='+q(text+'\n'+url)
    fb='https://www.facebook.com/sharer/sharer.php?u='+q(url)
    x='https://twitter.com/intent/tweet?text='+q(text)+'&url='+q(url)
    tg='https://t.me/share/url?url='+q(url)+'&text='+q(text)
    if lang=='ar': wl,cl,ok='📲 واتساب','🔗 نسخ الرابط','✓ تم النسخ';fl,xl,tl='فيسبوك','إكس','تيليجرام'
    else: wl,cl,ok='📲 WhatsApp','🔗 Copy link','✓ Copied';fl,xl,tl='Facebook','X','Telegram'
    btns=''.join('<a class="wa" target="_blank" rel="noopener" href="%s">%s</a>'%(_h.escape(u,quote=True),l) for u,l in ((wa,wl),(fb,fl),(x,xl),(tg,tl)))
    btn='<button type="button" class="cp" data-u="%s" data-t="%s" data-l="%s" data-ok="%s">%s</button></div>'%(_h.escape(url,quote=True),_h.escape(text,quote=True),_h.escape(cl,quote=True),_h.escape(ok,quote=True),_h.escape(cl))
    return '<div class="nsh">'+btns+btn
