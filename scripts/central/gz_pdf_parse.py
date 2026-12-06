# Parses Giza zone fixtures PDFs (RTL tables, visual-order glyphs) via pdftotext -bbox. Usage: gz_pdf_parse.py file.pdf -> JSON rows
import re,html,subprocess,sys,json,unicodedata
def words(pdf,pg):
    s=subprocess.run(['pdftotext','-bbox','-f',str(pg),'-l',str(pg),pdf,'-'],capture_output=True,text=True).stdout
    return [(float(a),float(b),float(c),float(d),html.unescape(t)) for a,b,c,d,t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',s)]
def rev(t):
    r=t[::-1]
    return r.translate(str.maketrans('()','()'.__reversed__() if False else ')('))  # swap mirrored brackets
def isnum(t): return re.fullmatch(r'[\d:/]+',t) is not None
def parse_page(pdf,pg):
    W=words(pdf,pg)
    W=[w for w in W if not re.fullmatch(r'(المجموعة|االولي|الاولي|االولى|الأولى|والثانية|الثانية|الثالثة|والرابعة|الرابعة|والثالثة|:|الأسبوع|األسبوع|الثاني|الأول|االول|الثالث|الرابع|والخامسة|الخامسة|الاولى)',rev(w[4]))]
    txt=' '.join(rev(t) if not isnum(t) else t for *_,t in W)
    if 'الفريقان' not in txt: return None
    # anchors: court numbers in x 100-135 below header
    heads=sorted(y for x0,y,x1,y1,t in W if rev(t)=='م' and x0>525)
    secs=[]
    for i,hy in enumerate(heads): secs.append((hy,heads[i+1] if i+1<len(heads) else 9999))
    out=[]
    for hy,ey in secs:
        sw=[w for w in W if hy<=w[1]<ey-0.1]
        # section header title (group) is just before next heads; exclude words above next 'م' header by ey bound (title is above header, so it belongs to previous section tail) -> filter words by x/y type anyway
        courtw=[w for w in sw if 100<=w[0]<=135 and re.fullmatch(r'\d+',w[4]) and w[1]>hy+10]
        timew=[w for w in sw if w[2]<100 and re.fullmatch(r'\d+(:\d+)?',w[4]) and w[1]>hy+10]
        court=[]
        for w in sorted(timew,key=lambda w:(w[1],-len(w[4]))):
            if court and abs(w[1]-court[-1][1])<10: continue
            court.append(w)
        if not court: continue
        ys=[w[1] for w in court]
        # date: words x>440 numeric
        dw=[w for w in sw if w[0]>=435 and w[1]>hy+10]
        dl=sorted(dw,key=lambda w:(round(w[1]),-w[0]))
        dts=re.findall(r'(\d{4})\D+(\d{1,2})\D+(\d{1,2})',' '.join(w[4] for w in dl if isnum(w[4])))
        # determine yr
        ds=None
        nums=[w for w in dw if isnum(w[4]) and '/' not in w[4]]
        yrw=[w for w in nums if len(w[4])==4]
        if yrw:
            yw=yrw[0]; line=sorted([w for w in nums if abs(w[1]-yw[1])<4],key=lambda w:-w[0])
            n=[w[4] for w in line]
            # visual order: day/month/year reversed -> printed '2026','11','13' left-to-right in x desc? take by x descending
            ds=n
        hdr=[w for w in W if rev(w[4])=='الفريقان' and abs(w[1]-hy)<12]
        mid=(hdr[0][0]+hdr[0][2])/2 if hdr else 327
        vw=[w for w in sw if 135<w[0]<225 and not isnum(w[4]) and w[1]>hy+10]
        vtxt=[(w[1],rev(w[4])) for w in vw]
        for k,cw in enumerate(court):
            lo=(ys[k-1]+ys[k])/2 if k else hy+12
            hi=(ys[k]+ys[k+1])/2 if k+1<len(ys) else ys[k]+21
            tw=[w for w in timew if lo<=w[1]<hi or abs(w[1]-cw[1])<8]
            tm=cw[4]
            cc=[w for w in courtw if abs(w[1]-cw[1])<9]
            crt=min(cc,key=lambda w:abs(w[1]-cw[1]))[4] if cc else None
            rw=sorted([w for w in sw if 226<=(w[0]+w[2])/2<=447 and lo<=w[1]+4<hi+0 and not (w[1]<hy+12)],key=lambda w:(round(w[1]/6),-w[0]))
            right=[w for w in rw if (w[0]+w[2])/2>=mid]; left=[w for w in rw if (w[0]+w[2])/2<mid]
            def nm(L): return re.sub(r'\s+',' ',' '.join(rev(w[4]) for w in sorted(L,key=lambda w:(round(w[1]/8),-w[0])))).strip()
            out.append(dict(page=pg,date=ds,court=crt,time=tm,a=nm(right),b=nm(left),y=cw[1],sec=hy))
        out.append(dict(page=pg,venue=vtxt,sec=hy))
    return out
if __name__=='__main__':
    pdf=sys.argv[1]; n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
    for pg in range(1,n+1):
        r=parse_page(pdf,pg)
        if r: 
            for x in r: print(pg,json.dumps(x,ensure_ascii=False))
