# -*- coding: utf-8 -*-
"""Owner rule 14 Dec 2026: every hashtag block carries two lines — Arabic and English
(4-6 tags each, no duplicates of the same tag in another form).

Finds a paragraph that holds Arabic hashtags and makes sure an English hashtag line
follows it, built from the page's own words (competition, age group, region, clubs).
Idempotent: pages that already carry the English line are left alone.

Usage: hashtags.py ROOT [FILE ...] [--dry]
"""
import html, os, re, sys

ROOT = sys.argv[1].rstrip('/')
DRY = '--dry' in sys.argv
FILES = [a for a in sys.argv[2:] if not a.startswith('--')]

AR_TAG = re.compile(r'#[ء-يA-Za-z0-9_]{3,}')

# keyword in the page's Arabic hashtags/text -> English tag
MAP = [
    ('كرة_السلة', '#Basketball'), ('كره_السله', '#Basketball'),
    ('مصر', '#EgyptBasketball'), ('الدوري', '#EgyptianLeague'), ('كأس', '#EgyptCup'),
    ('شابات', '#WomenBasketball'), ('ناشئات', '#GirlsBasketball'),
    ('شباب', '#YouthBasketball'), ('ناشئين', '#JuniorBasketball'),
    ('رجال', '#MensBasketball'), ('سيدات', '#WomensBasketball'),
    ('تحت_14', '#U14'), ('تحت_16', '#U16'), ('تحت_18', '#U18'), ('تحت_20', '#U20'),
    ('براعم', '#MiniBasket'),
    ('الإسكندرية', '#Alexandria'), ('الاسكندرية', '#Alexandria'),
    ('القاهرة', '#Cairo'), ('الجيزة', '#Giza'), ('الدقهلية', '#Dakahlia'),
    ('دمياط', '#Damietta'), ('الشرقية', '#Sharqia'), ('الغربية', '#Gharbia'),
    ('البحيرة', '#Beheira'), ('بورسعيد', '#PortSaid'), ('أسيوط', '#Asyut'),
    ('قنا', '#Qena'), ('الأقصر', '#Luxor'), ('السويس', '#Suez'),
    ('الأهلي', '#AlAhly'), ('الزمالك', '#Zamalek'), ('سموحة', '#Smouha'),
    ('سبورتنج', '#Sporting'), ('الاتحاد', '#AlIttihad'), ('الجزيرة', '#Gezira'),
    ('الأوليمبي', '#Olympi'), ('الجيش', '#ElGaish'), ('الصيد', '#ElSaid'),
    ('الشمس', '#ElShams'), ('الزهور', '#ElZohour'), ('دجلة', '#Degla'),
    ('ريباوند', '#Rebound'), ('الترام', '#Tram'), ('الجياد', '#ElGiyad'),
    ('الحوار', '#ElHiwar'), ('بتروجيت', '#Petrojet'), ('المصرية_للاتصالات', '#TelecomEgypt'),
    ('ترتيب', '#Standings'), ('نتايج', '#Results'), ('نتائج', '#Results'),
    ('WBLA', '#WBLA2026'), ('إفريقيا', '#AfricaBasketball'), ('افريقيا', '#AfricaBasketball'),
    ('3x3', '#3x3'), ('ثلاثيات', '#3x3'),
]


def english_tags(text, limit=6):
    tags = []
    for key, tag in MAP:
        if key in text and tag not in tags:
            tags.append(tag)
    for base in ('#Basketball', '#EgyptBasketball'):
        if base not in tags:
            tags.insert(0, base)
    # de-dup while keeping order, then trim to 4-6
    seen, out = set(), []
    for t in tags:
        if t.lower() not in seen:
            seen.add(t.lower()); out.append(t)
    return out[:limit] if len(out) >= 4 else out + ['#EgyBasketball'][:max(0, 4 - len(out))]


def fix(path):
    s = open(path, encoding='utf8').read()
    if 'class="tags-en"' in s or 'class="tags-en"' in s:
        return s, False
    tags = AR_TAG.findall(s)
    if not tags:
        return s, False
    # the paragraph that carries the Arabic hashtags
    m = None
    for cand in re.finditer(r'<p[^>]*>(?:(?!</p>).)*#[ء-ي][^<]*</p>', s, re.S):
        m = cand
    if not m:
        return s, False
    body = m.group(0)
    if 'tags-en' in body:
        return s, False
    plain = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    en = english_tags(plain)
    line = '<p class="tags-en" style="direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700">%s</p>' % ' '.join(en)
    return s[:m.end()] + line + s[m.end():], True


def main():
    files = FILES or []
    if not files:
        for base in ('p', 'en/p'):
            d = os.path.join(ROOT, base)
            files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.html')]
    n = 0
    for f in files:
        if not os.path.exists(f):
            continue
        new, changed = fix(f)
        if changed:
            n += 1
            if not DRY:
                open(f, 'w', encoding='utf8').write(new)
    print('files %d | updated %d%s' % (len(files), n, ' (dry)' if DRY else ''))


if __name__ == '__main__':
    main()
