#!/usr/bin/env python3
"""
add_internal_links.py  -  إضافة روابط داخلية لموقع egybasketball.com

الاستخدام:
  # 1) توليد ملف المطابقة للمراجعة (لا يعدّل أي ملف)
  python3 add_internal_links.py map  --root /path/to/repo --out link-map.json

  # 2) تجربة بدون تعديل (dry-run): تطبع تقرير بس
  python3 add_internal_links.py apply --root /path/to/repo --lang ar
  python3 add_internal_links.py apply --root /path/to/repo --lang en

  # 3) التطبيق الفعلي (على فرع جديد!) - ممكن تحدد ملفات بس
  python3 add_internal_links.py apply --root /path/to/repo --lang ar --write
  python3 add_internal_links.py apply --root /path/to/repo --lang ar --write --only p/c-u14-boys.html p/t-al-ahly.html

القواعد (المرحلة 1):
  A) أسماء الفرق/الأندية في أعمدة الفريق بالجداول -> صفحة الفريق/النادي
  B) "المنطقة:" في قائمة معلومات الفريق -> صفحة المنطقة
  C) "المشاركات:" -> صفحة الفئة السنية (c-/z-/s-/matches-)
  D) مصطلحات التعلّم -> أول ظهور في كل صفحة تعليمية
أمان:
  - مفيش اسم بيتربط لو هو ملتبس بين صفحتين ومنطقة الصفحة مش بتحسم (بيتسجّل في التقرير للمراجعة اليدوية)
  - الصفحة ما بتربطش نفسها
  - اللي جوه <a> أو عناوين h1-h6 أو script/style ما بيتلمسش
  - لو الصفحات بتتولّد من سكريبت: عدّلوا المولّد، وإلا هتتمسح الروابط في أول تحديث
"""
import argparse, collections, glob, json, os, re, sys
from html import unescape

REG = {'alex', 'ps', 'gz', 'shq', 'bhr'}          # بادئات المناطق في أسماء الملفات
CAIRO_ALIASES = {'م ش الجزيره': 't-markaz-shabab-el-gezira.html'}
HEAD_AR = re.compile(r'^(الفريق|الفريق الاول|الفريق الثاني|الخصم|النادي المضيف|النادي)$')
HEAD_EN = re.compile(r'^(team|team 1|team 2|first team|second team|opponent|home|away|home club|club)$', re.I)

REGION_LABELS = {
    'ar': {'القاهرة والمحافظات': 'cairo.html', 'منطقة الجيزة': 'z-giza.html',
           'منطقة الشرقية': 'z-sharqia.html', 'منطقة بورسعيد': 'z-portsaid.html',
           'منطقة البحيرة': 'z-beheira.html'},
    'en': {'Cairo and other governorates': 'cairo.html', 'Giza Region': 'z-giza.html',
           'Sharqia Region': 'z-sharqia.html', 'Port Said Region': 'z-portsaid.html',
           'Beheira Region': 'z-beheira.html'},
}
LEARN_TERMS = {
    'ar': [('الدربلة', 'basketball-dribbling.html'), ('التمرير', 'basketball-passing.html'),
           ('التصويب', 'basketball-shooting.html'), ('الريباوند', 'basketball-rebounding.html'),
           ('الدفاع', 'basketball-defense-basics.html'), ('اللاي أب', 'basketball-layups-jump-shots.html')],
    'en': [('dribbling', 'basketball-dribbling.html'), ('passing', 'basketball-passing.html'),
           ('shooting', 'basketball-shooting.html'), ('rebounding', 'basketball-rebounding.html'),
           ('defense', 'basketball-defense-basics.html')],
}
LEARN_GLOB = ('learn-', 'basketball-', 'safety-')

# ---------- أدوات ----------
def N(t):
    t = unescape(re.sub(r'<[^>]+>', '', t)).strip()
    t = re.sub(r'[\u064B-\u065F\u0640]', '', t)
    t = (t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
          .replace('ى', 'ي').replace('ة', 'ه'))
    t = t.replace('.', ' ')
    return re.sub(r'\s+', ' ', t).strip().lower()

def read(f):
    with open(f, encoding='utf-8', newline='') as h: return h.read()

def write(f, s):
    with open(f, 'w', encoding='utf-8', newline='') as h: h.write(s)

def pfx(lang): return 'en-' if lang == 'en' else ''

def kind(base, lang):
    """اسم الملف بدون بادئة en- (t- و club- ملفاتها بدون بادئة في النسختين)"""
    return base[3:] if lang == 'en' and base.startswith('en-') else base

def page_dir(root, lang): return os.path.join(root, 'p' if lang == 'ar' else os.path.join('en', 'p'))

def region_of(fname):
    m = re.match(r'(?:en-)?(?:t|z|club)-([a-z0-9]+)-', os.path.basename(fname))
    return m.group(1) if m and m.group(1) in REG else 'default'

BODY_RE = re.compile(r"(<article class='post-outer-container'>)(.*?)(</article>)", re.S)

def h1(s):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return N(m.group(1)) if m else None

def build_map(root, lang):
    d = page_dir(root, lang)
    teams, clubs = collections.defaultdict(list), collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(d, 't-*.html'))):
        if os.path.basename(f) in ('t-telecom-egypt-2.html','t-degla-maadi.html','t-city-club.html'): continue   # new club pages: not link targets in phase 1
        if re.search(r'-u\d\d-(boys|girls)', os.path.basename(f)): continue   # generated team-entry pages are not link targets (phase 1: no existing page changes)
        n = h1(read(f)); 
        if n: teams[n].append(os.path.basename(f))
    for f in sorted(glob.glob(os.path.join(d, 'club-*.html'))):
        n = h1(read(f))
        if n: clubs[n].append(os.path.basename(f))
    return {'teams': dict(teams), 'clubs': dict(clubs)}

def resolve(cands, page_file):
    """يرجّع (ملف, سبب) - سبب None لو اتحسم."""
    if len(cands) == 1:
        if region_of(cands[0]) != region_of(page_file): return None, 'cross-region'
        return cands[0], None
    if os.path.basename(page_file) in cands: return os.path.basename(page_file), None
    pr = region_of(page_file)
    same = [c for c in cands if region_of(c) == pr]
    if len(same) == 1: return same[0], None
    return None, 'ambiguous'

# ---------- A) جداول ----------
def link_tables(body, page_file, maps, hrefs_ok, rep):
    names = {}
    for k, v in maps['clubs'].items(): names[k] = v
    for k, v in maps['teams'].items(): names[k] = v      # الفرق لها أولوية على الأندية

    def table_fn(m):
        tbl = m.group(0)
        first = next((r for r in re.findall(r'<tr[^>]*>.*?</tr>', tbl, re.S) if '<th' in r), None)
        if not first: return tbl
        heads = [N(x) for x in re.findall(r'<th[^>]*>(.*?)</th>', first, re.S)]
        cols = {i for i, h in enumerate(heads) if HEAD_AR.match(h) or HEAD_EN.match(h)}
        if not cols: return tbl
        def row_fn(rm):
            row = rm.group(0)
            tds = list(re.finditer(r'<td([^>]*)>(.*?)</td>', row, re.S))
            if not tds or any('colspan' in t.group(1) for t in tds): return row
            out, last = [], 0
            for i, t in enumerate(tds):
                inner = t.group(2)
                out.append(row[last:t.start()]); last = t.end()
                new = t.group(0)
                if i in cols and '<a ' not in inner:
                    lead = re.match(r'^([^<]+)(<.*)?$', inner, re.S)
                    name_txt, tail = (lead.group(1), lead.group(2) or '') if lead else (None, '')
                    key = N(name_txt) if name_txt is not None else None
                    if key is None and re.fullmatch(r'\s*<(b|strong|span)[^>]*>[^<]*</\1>\s*', inner):
                        key, name_txt, tail = N(inner), None, ''
                    cands = names.get(key) if key else None
                    if key in CAIRO_ALIASES and region_of(page_file) == 'default': cands = [CAIRO_ALIASES[key]]
                    elif not cands and key in maps.get('aliases', {}): cands = [maps['aliases'][key]]
                    if cands:
                        target, why = resolve(cands, page_file)
                        if why: rep['ambiguous'][f'{key} @ {os.path.basename(page_file)}'] += 1
                        elif target == os.path.basename(page_file): rep['self_skipped'] += 1
                        else:
                            link = (f'<a href="{target}">{name_txt}</a>{tail}' if name_txt is not None
                                    else f'<a href="{target}">{inner}</a>')
                            new = f'<td{t.group(1)}>{link}</td>'
                            rep['table_links'] += 1
                    elif key and not re.fullmatch(r'[\d\W]+', key):
                        rep['unmatched_team_cells'][key] += 1
                out.append(new)
            out.append(row[last:])
            return ''.join(out)
        return re.sub(r'<tr[^>]*>.*?</tr>', row_fn, tbl, flags=re.S)
    return re.sub(r'<table.*?</table>', table_fn, body, flags=re.S)

# ---------- B + C) قوائم المعلومات ----------
def age_target(item, page_file, d, lang):
    GW = {'أولاد': 'boys', 'بنات': 'girls', 'ناشئين': 'boys', 'ناشئات': 'girls', 'شباب': 'boys', 'شابات': 'girls'}
    if lang == 'ar':
        m = re.search(r'(ناشئين|ناشئات|شباب|شابات|أولاد|بنات)\s*تحت\s*(\d+)\s*سنة', item)
        if m: g, n = GW[m.group(1)], m.group(2)
        else:
            m = re.search(r'تحت\s*(\d+)\s*سنة\s*(ناشئين|ناشئات|شباب|شابات|أولاد|بنات)', item)
            if not m: return None
            n, g = m.group(1), GW[m.group(2)]
    else:
        m = re.search(r'(?:Under\s*|U)(\d+)\s*(boys|girls)', item, re.I)
        if not m: return None
        n, g = m.group(1), m.group(2).lower()
    young = int(n) <= 13
    pr = region_of(page_file)
    cands = []
    P = pfx(lang)
    if young:   # U13 and younger: fixtures pages only, never results/standings pages
        if pr == 'gz': cands.append(f'{P}matches-gz-u{n}-{g}.html')
        if pr == 'default': cands.append(f'{P}matches-u{n}-{g}.html')
    else:
        if pr in REG - {'alex'}: cands.append(f'{P}z-{pr}-u{n}-{g}.html')
        if pr == 'alex': cands.append(f'{P}s-alexandria-u{n}.html')
        if pr == 'default': cands += [f'{P}c-u{n}-{g}.html']
    return next((c for c in cands if os.path.exists(os.path.join(d, c))), None)

def link_info(body, page_file, d, lang, rep):
    lab = {'ar': ('المنطقة', 'المشاركات', '،'), 'en': ('Region', 'Competitions', ',')}[lang]
    def li_fn(m):
        label, rest = m.group(1), m.group(2)
        if '<a ' in rest: return m.group(0)
        if label == lab[0]:
            t = REGION_LABELS[lang].get(rest.strip())
            t = pfx(lang) + t if t else t
            if t and os.path.exists(os.path.join(d, t)):
                rep['region_links'] += 1
                return f'<li>{label}: <a href="{t}">{rest.strip()}</a></li>'
            rep['unmapped_regions'][rest.strip()] += 1
            return m.group(0)
        items = [x.strip() for x in rest.split(lab[2])]
        new, changed = [], 0
        for it in items:
            t = age_target(it, page_file, d, lang)
            if t: new.append(f'<a href="{t}">{it}</a>'); changed += 1
            else: new.append(it)
        rep['age_links'] += changed
        return f'<li>{label}: ' + (lab[2] + ' ').join(new) + '</li>' if changed else m.group(0)
    pat = rf'<li>({lab[0]}|{lab[1]})\s*:\s*(.*?)</li>'
    return re.sub(pat, li_fn, body, flags=re.S)

# ---------- D) مصطلحات التعلّم ----------
SKIP = {'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'summary', 'title', 'button'}
def link_terms(body, page_file, lang, rep):
    terms = [(t, pfx(lang) + p) for t, p in LEARN_TERMS[lang] if pfx(lang) + p != os.path.basename(page_file)]
    done, skip, inp = set(), collections.Counter(), collections.Counter()
    for _, tg in terms:
        if f'href="{tg}' in body: done.add(tg)      # لو الصفحة فيها رابط للهدف بالفعل، ما نكررش
    out = []
    for part in re.split(r'(<[^>]+>)', body):
        if part.startswith('<'):
            tm = re.match(r'<(/?)([a-zA-Z0-9]+)', part)
            if tm:
                tag, closing = tm.group(2).lower(), bool(tm.group(1))
                if tag in SKIP: skip[tag] += -1 if closing else 1
                if tag in ('p', 'li'): inp[tag] += -1 if closing else 1
            out.append(part); continue
        if sum(v for v in skip.values() if v > 0) or not sum(v for v in inp.values() if v > 0):
            out.append(part); continue
        for term, target in terms:
            if target in done: continue
            if lang == 'ar':
                rx = re.compile(r'(?<![\u0600-\u06FF])(' + re.escape(term) + r')(?![\u0600-\u06FF])')
            else:
                rx = re.compile(r'\b(' + re.escape(term) + r')\b', re.I)
            m = rx.search(part)
            if m:
                part = part[:m.start()] + f'<a href="{target}">{m.group(1)}</a>' + part[m.end():]
                done.add(target); rep['term_links'] += 1
        out.append(part)
    return ''.join(out)

# ---------- التشغيل ----------
def cmd_map(a):
    res = {l: build_map(a.root, l) for l in ('ar', 'en')}
    amb = {l: {k: v for t in ('teams', 'clubs') for k, v in res[l][t].items() if len(v) > 1} for l in res}
    out = {'maps': res, 'ambiguous_review': amb}
    write(a.out, json.dumps(out, ensure_ascii=False, indent=1))
    print(f"فرق ar: {len(res['ar']['teams'])} اسم | أندية ar: {len(res['ar']['clubs'])} | ملتبسة ar: {len(amb['ar'])}")
    for k, v in amb['ar'].items(): print('  ', k, '->', v)

def cmd_apply(a):
    d = page_dir(a.root, a.lang)
    maps = build_map(a.root, a.lang)
    maps['aliases'] = {N(k): v for k, v in json.load(open(a.aliases, encoding='utf-8')).items() if not k.startswith('_')} if a.aliases else {}
    files = ([os.path.join(a.root, f) for f in a.only] if a.only else sorted(glob.glob(os.path.join(d, '*.html'))))
    tot = collections.Counter(); amb = collections.Counter(); unm = collections.Counter(); unr = collections.Counter()
    changed_files = 0
    for f in files:
        s = read(f); m = BODY_RE.search(s)
        if not m: continue
        base = kind(os.path.basename(f), a.lang)
        rep = {'table_links': 0, 'self_skipped': 0, 'region_links': 0, 'age_links': 0, 'term_links': 0,
               'ambiguous': collections.Counter(), 'unmatched_team_cells': collections.Counter(),
               'unmapped_regions': collections.Counter()}
        body = m.group(2)
        if base.startswith(('t-', 'club-', 'c-', 'z-', 'matches', 'standings', 'results')):
            body = link_tables(body, f, maps, None, rep)
        if base.startswith(('t-', 'club-')):
            body = link_info(body, f, d, a.lang, rep)
        if base.startswith(LEARN_GLOB) and not a.no_terms:
            body = link_terms(body, f, a.lang, rep)
        if body != m.group(2):
            changed_files += 1
            if a.write: write(f, s[:m.start(2)] + body + s[m.end(2):])
        for k in ('table_links', 'self_skipped', 'region_links', 'age_links', 'term_links'): tot[k] += rep[k]
        amb.update(rep['ambiguous']); unm.update(rep['unmatched_team_cells']); unr.update(rep['unmapped_regions'])
    if a.dump_unmatched: write(a.dump_unmatched, json.dumps(dict(unm.most_common()), ensure_ascii=False, indent=1))
    print(('تم التعديل' if a.write else 'تجربة (dry-run) - لا تعديل'), '| ملفات متغيّرة:', changed_files)
    for k, v in tot.items(): print(f'  {k}: {v}')
    print('  ملتبس (محتاج مراجعة يدوية):', sum(amb.values()), 'حالة /', len(amb), 'نوع')
    for k, v in amb.most_common(15): print('     ', k, v)
    print('  أسماء في أعمدة الفريق مالهاش صفحة (أكتر 15):')
    for k, v in unm.most_common(15): print('     ', k, v)
    if unr: print('  مناطق مش موجودة في الخريطة:', dict(unr))

def run_chain():
    root = os.environ.get('SITE_ROOT', '/tmp/gm')
    for lang in ('ar', 'en'):
        class A: pass
        a = A(); a.root = root; a.lang = lang; a.write = True; a.only = None; a.no_terms = False; a.aliases = None; a.dump_unmatched = None
        cmd_apply(a)

if len(sys.argv) == 1:
    run_chain(); sys.exit(0)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    m = sp.add_parser('map'); m.add_argument('--root', required=True); m.add_argument('--out', default='link-map.json')
    p = sp.add_parser('apply'); p.add_argument('--root', required=True); p.add_argument('--lang', choices=['ar', 'en'], required=True)
    p.add_argument('--write', action='store_true'); p.add_argument('--only', nargs='*'); p.add_argument('--no-terms', action='store_true'); p.add_argument('--aliases', help='ملف JSON: اسم مكتوب في الجدول -> اسم ملف صفحة')
    p.add_argument('--dump-unmatched', help='يكتب كل الأسماء اللي ملهاش صفحة في ملف JSON للمراجعة')
    a = ap.parse_args()
    {'map': cmd_map, 'apply': cmd_apply}[a.cmd](a)
