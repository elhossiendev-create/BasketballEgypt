# -*- coding: utf-8 -*-
"""No Arabic in an English page title.

English pages built from Arabic sources (team pages, redirect stubs) can inherit an Arabic team name
in <title> and <h1>. The site's publish gate treats that as blocking, and a reader sees Arabic where
the page promises English. This rewrites the Arabic run with the name from names_en (kind ignored,
first match wins) and falls back to a literal transliteration, then applies the same text to the H1.

Usage: en_titles_fix.py [ROOT] [--apply]
"""
import os, re, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
CH = {'ا': 'a', 'أ': 'a', 'إ': 'e', 'آ': 'a', 'ب': 'b', 'ت': 't', 'ث': 'th', 'ج': 'g', 'ح': 'h', 'خ': 'kh',
      'د': 'd', 'ذ': 'z', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh', 'ص': 's', 'ض': 'd', 'ط': 't', 'ظ': 'z',
      'ع': 'a', 'غ': 'gh', 'ف': 'f', 'ق': 'q', 'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'ه': 'h', 'ة': 'a',
      'و': 'o', 'ي': 'i', 'ى': 'a', 'ئ': 'e', 'ؤ': 'o', 'ء': '', ' ': ''}
AR = re.compile(r'[\u0600-\u06FF][\u0600-\u06FF\s\.]*')
STUB_AR = 'تحويل'
STUB_EN = 'Page moved'

en = {}
try:
    con = sqlite3.connect(DB)
    for ar, n in con.execute("select name_ar,name_en from names_en where name_en is not null and name_en<>''"):
        en.setdefault(ar.strip(), n)
    con.close()
except Exception as e:
    print('warning: names_en unavailable (%s)' % e)


def tl(w):
    return ''.join(CH.get(ch, ch) for ch in w if ch not in 'ًٌٍَُِّْ')


def english(seg):
    seg = seg.strip()
    return en.get(seg) or en.get(seg.split('|')[0].strip()) or tl(seg).strip().title()


fixed = 0
for f in sorted(os.listdir(os.path.join(ROOT, 'en/p'))):
    if not f.endswith('.html'):
        continue
    p = os.path.join(ROOT, 'en/p', f)
    s = open(p, encoding='utf8', errors='ignore').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    if not m or not AR.search(m.group(1)):
        continue
    t = m.group(1)
    if STUB_AR in t:                       # redirect stub that landed in the English tree
        s = s.replace(t, 'Page moved — Egy Basketball')
        s = s.replace('الصفحة اتنقلت. لو مافتحتش لوحدها', 'This page has moved. If it does not open by itself')
    else:
        new = t
        for seg in sorted(set(AR.findall(t)), key=len, reverse=True):
            if seg.strip():
                new = new.replace(seg, english(seg))
        s = s.replace(t, new)
    s = re.sub(r'(<h1[^>]*>)(.*?)(</h1>)',
               lambda mm: mm.group(1) + AR.sub(lambda x: english(x.group(0)), mm.group(2)) + mm.group(3),
               s, flags=re.S)
    if APPLY:
        open(p, 'w', encoding='utf8').write(s)
    fixed += 1
print('en_titles_fix: %d page(s)%s' % (fixed, '' if APPLY else ' (dry run)'))
