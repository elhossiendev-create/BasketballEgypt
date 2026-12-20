#!/usr/bin/env python3
"""Owner rule (20 Dec 2026): a stage name never sits inside a match card label, inside a
team page's fixture-table date cell, or as an '(appeared in ...)' note in a standings table.
The card shows the two teams, the date, the time and the venue only.
Run: python3 scripts/strip_stage_labels.py [/tmp/gm]
"""
import glob, html, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
BLOCK = {'الدوري', 'الإياب', 'بعد اللقطة', 'المباريات القادمة'}
SKIP_SMALL = ('تقديرية', 'المراكز ١')
STAGE_SEG = re.compile(r'^(?:ملحق )?(?:الأدوار|الدور|دور|ربع|قبل|النهائي|النهائيات|تحديد المراكز|الدورة المجمعة|الفاصلة|المرحلة الترتيبية|النخبة)\b|^(?:التمهيدي|الثمانية|النهائي)$')
SEP = re.compile(r'\s*[—–\-·|]\s*')
MARKERS = ('الدور', 'قبل النهائي', 'ربع النهائي', 'تحديد المراكز', 'الدورة المجمعة', 'الفاصلة', 'ملحق', 'ظهر في')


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


def build(names):
    alt = '|'.join(re.escape(n) for n in names)
    esc = '|'.join(re.escape(html.escape(n)) for n in names)
    both = '(?:%s|%s)' % (alt, esc)
    card = re.compile(r'\s*[—–\-·|]\s*' + both + r'(?=\s*[—–\-·|]|\s*$)')
    lead = re.compile(r'^' + both + r'\s*[—–\-·|]\s*')
    cell = re.compile(r'(<td[^>]*>\s*[^<>]{1,40}?)\s*(?:<br>\s*)?<small>' + both + r'</small>')
    annot = re.compile(r'\s*<small>\(ظهر في[^<]{0,40}\)</small>')
    return card, lead, cell, annot


def clean_label(inner, names, card, lead):
    out = lead.sub('', card.sub('', inner))
    out = re.sub(r'\s*[—–\-·|]\s*(?=[—–\-·|])', '', out)
    out = re.sub(r'\s{2,}', ' ', out).strip(' —–-·|')
    return out


def main(paths=None):
    names = stage_names()
    if not names:
        print('no stage names; nothing to do'); return 0
    card, lead, cell, annot = build(names)
    files = paths or glob.glob('p/*.html')
    changed = labels = 0
    def fix(m):
        nonlocal labels
        inner = m.group(1)
        if any(s in inner for s in SKIP_SMALL) or not any(k in inner for k in MARKERS):
            return m.group(0)
        new = clean_label(inner, names, card, lead)
        if new != inner:
            labels += 1
            return '<small>' + new + '</small>'
        return m.group(0)
    for f in files:
        s = open(f, encoding='utf8').read()
        if '<small>' not in s or not any(k in s for k in MARKERS):
            continue
        new = re.sub(r'<small>(.*?)</small>', fix, s, flags=re.S)
        if '<td' in new:
            new, k = cell.subn(r'\1', new); labels += k
        new, k = annot.subn('', new); labels += k
        if new != s:
            open(f, 'w', encoding='utf8').write(new)
            changed += 1
    print('strip_stage_labels: files changed %d, labels cleaned %d' % (changed, labels))
    return 0


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0].rstrip('/').endswith('gm'):
        os.chdir(args[0]); args = args[1:]
    sys.exit(main(args))
