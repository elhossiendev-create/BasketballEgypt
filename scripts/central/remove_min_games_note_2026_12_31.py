# -*- coding: utf-8 -*-
"""«أقل من N مباريات — مش داخلة في الترتيب»: تتشال من كل صفحات الموقع (عربي/إنجليزي/فرنسي).

طلب المالك (٣١ ديسمبر ٢٠٢٦، عن طريق Main): الجملة دي تتشال من كل جداول الترتيب ومن القالب.
السكربت بيشيل السطر/الجملة من الصفحات المتولدة، وبينضّف أي «، و» أو مسافات سايبة وراها.
القاعدة نفسها (مين يدخل الترتيب) زي ما هي — الكلام اللي بيتشال بس.
Idempotent. Usage: remove_min_games_note_2026_12_31.py ROOT [--apply]
"""
import glob, io, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
AR_N = r'[0-9٠-٩]+'
PATS = [
    # سطر جدول كامل فيه الجملة
    (re.compile(r'<tr[^>]*>(?:(?!</tr>).)*?(?:أقل من\s*' + AR_N + r'\s*مباريات|Fewer than\s*\d+\s*(?:games|matches)|moins de\s*\d+\s*matchs)(?:(?!</tr>).)*?</tr>', re.S), ''),
    # جملة كاملة
    (re.compile(r'[،,]\s*وأي لاعبة لعبت أقل من\s*' + AR_N + r'\s*مباريات مش داخلة[^.<]{0,20}\.'), '.'),
    (re.compile(r'[،,]\s*وأي لاعب لعبت? أقل من\s*' + AR_N + r'\s*مباريات مش داخلة[^.<]{0,20}\.'), '.'),
    (re.compile(r'[،,]\s*وأي لاعب[^.<]{0,40}أقل من\s*' + AR_N + r'\s*مباريات[^.<]{0,30}\.'), '.'),
    # عبارة لوحدها
    (re.compile(r'أقل من\s*' + AR_N + r'\s*مباريات\s*[—–-]?\s*مش داخلة(?:\s*في الترتيب)?\.?'), ''),
    (re.compile(r'أقل من\s*' + AR_N + r'\s*مباريات\s*مش داخلة\.?'), ''),
    (re.compile(r'Fewer than\s*\d+\s*(?:games|matches)\s*[—–-]?\s*not (?:ranked|counted)[^.<]{0,20}\.?', re.I), ''),
    (re.compile(r'moins de\s*\d+\s*matchs[^.<]{0,30}\.?', re.I), ''),
    # اللاعبات اللي لعبت أقل من ١٠ دقايق مش داخلة الترتيب
    (re.compile(r'اللاعبات اللي لعبت أقل من\s*' + AR_N + r'\s*دقايق\s*مش داخلة الترتيب\.?'), ''),
]
TIDY = [(re.compile(r'،\s*\.'), '.'), (re.compile(r'\s{2,}'), ' '), (re.compile(r'،\s*</p>'), '</p>')]

files = hits = 0
for pat in ('p/*.html', 'en/p/*.html', 'fr/p/*.html', '*.html', 'en/*.html', 'fr/*.html'):
    for p in glob.glob(os.path.join(ROOT, pat)):
        s = io.open(p, encoding='utf8').read(); o = s
        for rx, rep in PATS:
            s2 = rx.sub(rep, s)
            if s2 != s:
                hits += 1
                s = s2
        if s != o:
            for rx, rep in TIDY:
                s = rx.sub(rep, s)
            files += 1
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(s)
print('min-games note: %d file(s), %d replacement(s) | %s' % (files, hits, 'applied' if APPLY else 'dry run'))
