# -*- coding: utf-8 -*-
"""Inject (or refresh) a «مباريات اليوم والقادمة» block into a competition page.

Owner via Main 2026-12-14: every competition page should show its next fixtures, not
only its stage tables. The block is generated from the database (never typed by hand):
today through +7 days, plus any later scheduled match that already has a date.

Usage: upcoming_block.py ROOT PAGE_TOURNAMENTS [--days N] [--dry]
       PAGE_TOURNAMENTS is repeated as page=id,id (e.g. s-alexandria-u16.html=6,8)
Block markers: <!--UPCOMING--> … <!--/UPCOMING--> (replaced on re-run).
"""
import datetime, html, os, re, sqlite3, sys

ROOT = sys.argv[1].rstrip('/')
args = [a for a in sys.argv[2:] if not a.startswith('--')]
DAYS = 7
for a in sys.argv[2:]:
    if a.startswith('--days='):
        DAYS = int(a.split('=', 1)[1])
DRY = '--dry' in sys.argv
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
TODAY = os.environ.get('TODAY', datetime.date.today().isoformat())

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
DAYS_AR = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']


def ar(n):
    return str(n).translate(AR)


def date_ar(iso):
    d = datetime.date.fromisoformat(iso)
    return '%s %s %s' % (DAYS_AR[d.weekday()], ar(d.day), MONTHS[d.month - 1])


def time_ar(t):
    if not t:
        return 'الوقت يُعلن لاحقاً'
    h, m = t.split(':')[:2]
    h, m = int(h), int(m)
    return '%s:%s %s' % (h % 12 or 12, '%02d' % m, 'صباحاً' if h < 12 else 'مساءً')


def slug(path):
    return path


def rows_for(db, tids, start, end):
    q = """select m.id, m.match_date, m.match_time, m.status, m.score_a, m.score_b,
                  ta.name_ar a, tb.name_ar b, t.name_ar tour, v.name_ar venue
           from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
           join tournaments t on t.id=m.tournament_id left join venues v on v.id=m.venue_id
           where m.tournament_id in (%s) and m.match_date between ? and ?
             and m.status in ('scheduled','postponed')
           order by m.match_date, m.match_time nulls last, m.id""" % ','.join('?' * len(tids))
    return [dict(r) for r in db.execute(q, list(tids) + [start, end])]


def block(db, tids):
    start = TODAY
    end = (datetime.date.fromisoformat(TODAY) + datetime.timedelta(days=DAYS)).isoformat()
    rs = rows_for(db, tids, start, end)
    if not rs:
        return ''
    out = ['<!--UPCOMING--><div class="nw" style="direction:rtl;text-align:right;margin:14px 0 18px">',
           '<h2 style="margin:6px 0 2px;color:#1B2A41">مباريات اليوم والقادمة</h2>',
           '<p style="font-size:14px;color:#666;margin:0 0 8px">من قاعدة بيانات الموقع، %s إلى %s. المواعيد من الجدول الرسمي؛ اللي ملهوش وقت مسجّل بيظهر «الوقت يُعلن لاحقاً».</p>' % (date_ar(start), date_ar(end)),
           '<div style="overflow-x:auto"><table class="stt"><thead><tr><th style="width:30%">التاريخ</th><th>المباراة</th><th style="width:20%">الحالة</th></tr></thead><tbody>']
    for r in rs:
        when = '%s<br><small>%s</small>' % (date_ar(r['match_date']), time_ar(r['match_time']))
        match = '<a class="tl" href="m-%d.html">%s × %s</a>' % (r['id'], html.escape(r['a']), html.escape(r['b']))
        if r['venue']:
            match += '<br><small>%s</small>' % html.escape(r['venue'])
        state = 'مؤجلة' if r['status'] == 'postponed' else 'لم تُلعب بعد'
        out.append('<tr><td style="text-align:right;font-size:13px">%s</td><td class="t" style="text-align:right">%s</td><td>%s</td></tr>' % (when, match, state))
    out.append('</tbody></table></div></div><!--/UPCOMING-->')
    return ''.join(out)


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    changed = 0
    for spec in args:
        page, ids = spec.split('=', 1)
        tids = [int(x) for x in ids.split(',') if x.strip()]
        path = os.path.join(ROOT, 'p', page)
        if not os.path.exists(path):
            print('MISSING', page)
            continue
        s = open(path, encoding='utf8').read()
        new = block(db, tids)
        if '<!--UPCOMING-->' in s:
            s2 = re.sub(r'<!--UPCOMING-->.*?<!--/UPCOMING-->', new, s, flags=re.S)
        elif new:
            anchor = '<!--SHR-->' if '<!--SHR-->' in s else '</div></div> <p class="dt"'
            s2 = s.replace(anchor, new + anchor, 1) if anchor in s else s.replace('</body>', new + '</body>', 1)
        else:
            s2 = s
        if s2 != s:
            changed += 1
            if not DRY:
                open(path, 'w', encoding='utf8').write(s2)
            print('updated', page, 'rows', new.count('<tr>'))
        else:
            print('unchanged', page)
    print('changed', changed)


if __name__ == '__main__':
    main()
