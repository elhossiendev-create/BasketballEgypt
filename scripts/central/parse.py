import openpyxl, re, json, unicodedata

FILES = {
 '14boys.xlsx': 2, '14girls.xlsx': 4, '16boys.xlsx': 6, '16girls.xlsx': 8,
 '18boys.xlsx': 10, '18girls.xlsx': 12, '20boys.xlsx': 14, '20girls.xlsx': 16,
}

def norm(s):
    if s is None: return ''
    s = str(s).strip()
    s = s.replace('ى','ي').replace('ئ','ي')
    s = re.sub('[أإآ]','ا',s)
    s = s.replace('ة','ه')
    s = re.sub(r'\s+',' ',s)
    return s

def parse_date(v):
    if v is None: return None
    s = str(v)
    m = re.search(r'(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{4})', s)
    if m:
        d,mo,y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}"
    return None

out = []
for fn, tid in FILES.items():
    wb = openpyxl.load_workbook(f'/tmp/alex/{fn}', read_only=True, data_only=True)
    for sh in wb.sheetnames:
        ws = wb[sh]
        cur_date = None
        for row in ws.iter_rows(values_only=True):
            if row is None or len(row) < 6: continue
            m_num, dt, ta, sa, sb, tb = (list(row)+[None]*6)[:6]
            nd = parse_date(dt)
            if nd: cur_date = nd
            if ta is None or tb is None: continue
            try:
                fa = float(sa) if sa is not None else None
                fb = float(sb) if sb is not None else None
            except (TypeError, ValueError):
                continue
            if fa is None or fb is None: continue
            note = str(row[8]).strip() if len(row)>8 and row[8] else ''
            out.append(dict(tournament_id=tid, sheet=sh, date=cur_date,
                            team_a=str(ta).strip(), team_b=str(tb).strip(),
                            score_a=int(fa), score_b=int(fb), note=note))
json.dump(out, open('/tmp/alex/matches.json','w'), ensure_ascii=False)
print(len(out), 'matches parsed')
from collections import Counter
print(Counter((o['tournament_id']) for o in out))
