#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep the WBLA knockout fixtures table on the tournament pages.

The WBLA generators (wbla_hub.py, wbla_seo_cluster.py, gen_wbla_matches.py) only know group
matches, so they rewrite the tournament pages without the knockout rounds. This script re-applies
an idempotent <!--WBLA-KO--> block built from the database (tournament 115, knockout stage) to:
  p/wbla-2026.html, en/p/en-wbla-2026.html,
  p/wbla-2026-schedule.html, en/p/en-wbla-2026-schedule.html,
  p/wbla-2026-matches.html
Run it after those generators (it is hooked at the end of daily.sh tail).

Usage: wbla_ko_block.py [ROOT]
"""
import html, io, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 115
E = html.escape

SHORT = {'TM-00615': 'الأهلي', 'TM-00616': 'CNSS', 'TM-00617': 'FBA', 'TM-00619': 'فيروفياريو',
         'TM-00621': 'KPA', 'TM-00622': 'REG', 'TM-00623': 'APR', 'TM-00624': 'بريميرو',
         'TM-00625': 'FAP', 'TM-00626': 'MFM'}
SHORT_EN = {'TM-00615': 'Al Ahly', 'TM-00616': 'CNSS', 'TM-00617': 'FBA', 'TM-00619': 'Ferroviario',
            'TM-00621': 'KPA', 'TM-00622': 'REG', 'TM-00623': 'APR', 'TM-00624': 'Primeiro',
            'TM-00625': 'FAP', 'TM-00626': 'MFM'}
ROUND_AR = {17: 'تصفية المركزين ٩–١٠', 18: 'ربع النهائي', 19: 'ربع النهائي', 20: 'ربع النهائي',
            21: 'ربع النهائي', 22: 'تصفية المراكز ٥–٨', 23: 'تصفية المراكز ٥–٨', 24: 'نصف النهائي',
            25: 'نصف النهائي', 26: 'تحديد المركزين ٧–٨', 27: 'تحديد المركزين ٥–٦',
            28: 'المركز الثالث', 29: 'النهائي'}
ROUND_EN = {17: '9th-10th place', 18: 'Quarter-final', 19: 'Quarter-final', 20: 'Quarter-final',
            21: 'Quarter-final', 22: '5th-8th classification', 23: '5th-8th classification',
            24: 'Semi-final', 25: 'Semi-final', 26: '7th-8th place', 27: '5th-6th place',
            28: 'Third place', 29: 'Final'}
SLOT_EN = {'الخاسر من ربع النهائي': 'Loser of the quarter-final', 'الفائز من ربع النهائي': 'Winner of the quarter-final',
           'الخاسر من تصفية المراكز ٥–٨': 'Loser of the 5th-8th classification',
           'الفائز من تصفية المراكز ٥–٨': 'Winner of the 5th-8th classification',
           'الخاسر من نصف النهائي': 'Loser of the semi-final', 'الفائز من نصف النهائي': 'Winner of the semi-final'}
DAYS_AR = {'2026-12-17': 'الخميس ١٧ ديسمبر', '2026-12-18': 'الجمعة ١٨ ديسمبر',
           '2026-12-19': 'السبت ١٩ ديسمبر', '2026-12-20': 'الأحد ٢٠ ديسمبر'}
DAYS_EN = {'2026-12-17': 'Thursday 17 December', '2026-12-18': 'Friday 18 December',
           '2026-12-19': 'Saturday 19 December', '2026-12-20': 'Sunday 20 December'}

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
sid = db.execute("select id from stages where tournament_id=? and stage_type='knockout' order by ordinal", (TID,)).fetchone()
if not sid:
    print('wbla ko: no knockout stage, nothing to do')
    sys.exit(0)
rows = list(db.execute("""select m.id, m.match_date, m.match_time, m.match_no, m.slot_a, m.slot_b,
    ta.team_code ca, tb.team_code cb, ta.name_ar na, tb.name_ar nb, ta.name_en ea, tb.name_en eb,
    m.score_a sa, m.score_b sb, m.status mstatus
    from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
    where m.tournament_id=? and m.stage_id=? order by m.match_date, m.match_time""", (TID, sid[0])))


def slot_en(s):
    for k, v in SLOT_EN.items():
        if s and s.startswith(k):
            return v + s[len(k):]
    return s or ''


def block(lang):
    if lang == 'ar':
        h = ['<div class="tw"><table class="wb-t"><thead><tr><th>الدور</th><th>التاريخ</th><th>التوقيت</th>'
             '<th>المباراة</th><th>النتيجة</th></tr></thead><tbody>']
    else:
        h = ['<div class="tw"><table class="wb-t"><thead><tr><th>Round</th><th>Date</th><th>Time</th>'
             '<th>Match</th><th>Score</th></tr></thead><tbody>']
    for r in rows:
        if lang == 'ar':
            a = SHORT.get(r['ca'], r['na']) if r['ca'] else (r['slot_a'] or '')
            b = SHORT.get(r['cb'], r['nb']) if r['cb'] else (r['slot_b'] or '')
            rnd = ROUND_AR.get(r['match_no'], ''); day = DAYS_AR.get(r['match_date'], r['match_date'])
            st = ('%d – %d' % (r['sa'], r['sb'])) if (r['mstatus'] == 'finished' and r['sa'] is not None) else ''
        else:
            a = SHORT_EN.get(r['ca'], r['ea']) if r['ca'] else slot_en(r['slot_a'])
            b = SHORT_EN.get(r['cb'], r['eb']) if r['cb'] else slot_en(r['slot_b'])
            rnd = ROUND_EN.get(r['match_no'], ''); day = DAYS_EN.get(r['match_date'], r['match_date'])
            st = ('%d – %d' % (r['sa'], r['sb'])) if (r['mstatus'] == 'finished' and r['sa'] is not None) else ''
        h.append('<tr><td class="l">%s</td><td>%s</td><td dir="ltr">%s</td>'
                 '<td class="l"><a class="wb-a" href="wbla-match-%d.html">%s × %s</a></td><td>%s</td></tr>'
                 % (E(rnd), E(day), E(r['match_time']), r['id'], E(a), E(b), E(st)))
    h.append('</tbody></table></div>')
    h.append('<p>المواعيد بتوقيت القاهرة. المباريات اللي أطرافها لسه بتتحدد مكتوب مكان الفريق مين بيلعب فيها.</p>'
             if lang == 'ar' else
             '<p>Times are Cairo time. Where a side is still to be decided, the table says which game decides it.</p>')
    return '<!--WBLA-KO-->' + ''.join(h) + '<!--/WBLA-KO-->'


def apply(path, lang, anchor_h2):
    try:
        s = io.open(path, encoding='utf-8').read()
    except IOError:
        print('wbla ko: missing', path); return
    s = re.sub(r'<!--WBLA-KO-->.*?<!--/WBLA-KO-->', '', s, flags=re.S)
    if anchor_h2:
        pat = re.compile(r'(<h2[^>]*>' + re.escape(anchor_h2) + r'</h2>)', re.S)
        if not pat.search(s):
            print('wbla ko: anchor missing in', path); return
        s = pat.sub(lambda m: m.group(1) + block(lang), s, count=1)
    else:
        i = s.rfind('</article>')
        if i < 0:
            i = s.rfind('</body>')
        s = s[:i] + block(lang) + s[i:]
    io.open(path, 'w', encoding='utf-8').write(s)
    print('wbla ko: ok', path)


apply(ROOT + '/p/wbla-2026.html', 'ar', 'الأدوار')
apply(ROOT + '/en/p/en-wbla-2026.html', 'en', 'Knockout')
apply(ROOT + '/p/wbla-2026-schedule.html', 'ar', 'الأدوار الإقصائية وموعد النهائي')
apply(ROOT + '/en/p/en-wbla-2026-schedule.html', 'en', 'Knockout rounds and the final')
apply(ROOT + '/p/wbla-2026-matches.html', 'ar', None)
