#!/usr/bin/env python3
# Removes a stage name from the label line of a match card (owner rule, 20 Dec 2026):
# the card shows the two teams, the date, the time and the venue only.
# Applies to every generated page under p/ that renders match cards.
import glob, html, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
BLOCK = {'الدوري', 'الإياب', 'بعد اللقطة', 'المباريات القادمة'}
SKIP_SMALL = ('ظهر في', 'تقديرية', 'المراكز ١')
STAGE_SEG = re.compile(r'^(?:ملحق )?(?:الأدوار|الدور|دور|ربع|قبل|النهائي|النهائيات|تحديد المراكز|الدورة المجمعة|الفاصلة|المرحلة الترتيبية|النخبة)\b|^(?:التمهيدي|الثمانية|النهائي)$')
SEP = re.compile(r'\s*[—–\-·|]\s*')

def stage_names():
    names = set()
    try:
        db = sqlite3.connect(DB)
        for (n,) in db.execute("select distinct coalesce(nullif(display_ar,''),name_ar) from stages"):
            if n and n not in BLOCK and len(n) > 3:
                names.add(n)
    except Exception as e:
        print('stage list unavailable:', e)
    return sorted(names, key=len, reverse=True)

def drop_stage_segments(label, names):
    parts = SEP.split(label)
    if len(parts) < 2:
        return label
    keep = [x for x in parts if not (STAGE_SEG.match(x.strip()) or x.strip() in names)]
    if not keep or keep == parts:
        return label
    return ' | '.join(x.strip() for x in keep if x.strip())

def strip(label, names):
    out = label
    for n in names:
        for v in {n, html.escape(n)}:
            out = re.sub(r'\s*[—–\-·|]\s*' + re.escape(v) + r'(?=\s*[—–\-·|]|\s*$)', '', out)
            out = re.sub(r'^' + re.escape(v) + r'\s*[—–\-·|]\s*', '', out)
    out = re.sub(r'\s*[—–\-·|]\s*(?=[—–\-·|])', '', out)
    out = re.sub(r'\s{2,}', ' ', out).strip(' —–-·|')
    return out

def main(paths=None):
    names = stage_names()
    if not names:
        print('no stage names; nothing to do'); return 0
    files = paths or glob.glob('p/*.html')
    changed = removed = 0
    def fix(m):
        nonlocal removed
        inner = m.group(1)
        if any(s in inner for s in SKIP_SMALL):
            return m.group(0)
        new = strip(drop_stage_segments(inner, names), names)
        if new != inner:
            removed += 1
            return '<small>' + new + '</small>'
        return m.group(0)
    for f in files:
        s = open(f, encoding='utf8').read()
        new = re.sub(r'<small>(.*?)</small>', fix, s, flags=re.S)
        if new != s:
            open(f, 'w', encoding='utf8').write(new)
            changed += 1
    print('strip_stage_labels: files changed %d, labels cleaned %d' % (changed, removed))
    return 0

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0].rstrip('/').endswith('gm'):
        import os
        os.chdir(args[0]); args = args[1:]
    sys.exit(main(args))
