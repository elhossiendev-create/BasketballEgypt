# -*- coding: utf-8 -*-
"""شبكة أمان النتايج: تقرير واحد بالنتايج المشكوك فيها. مفيش تعديل تلقائي.

الاستخدام:
    python3 scripts/audit_results.py                 # آخر 30 يوم
    python3 scripts/audit_results.py --days 90
    python3 scripts/audit_results.py --match 3939    # فحص ماتش واحد بعد إدخاله
    python3 scripts/audit_results.py --all

الفحوصات:
  1) MIRROR   نفس الفريقين مسجلين مرتين بنفس النتيجة معكوسة
  2) FLIP     نفس الفريقين، الفايز اختلف والفرق كبير في الاتجاهين (علامة قلب)
  3) RECORD   فريق خسر أكتر من عدد ماتشاته (مستحيل) أو فاز أكتر من اللي لعب
  4) HOME     فريق قوي خسر بفارق كبير على ملعبه
  5) STRONG   فريق نسبة فوزه عالية خسر بفارق كبير
  6) WO       20-0 مش متعلّم انسحاب، أو انسحاب بأرقام غريبة
  7) REVERSED_PAIR  الفريقين لعبوا مرتين والفرق اتحول من +X لـ -X في نفس الملعب
"""
import os, re, sqlite3, sys, datetime

DB = os.environ.get('MULTI_DB') or ('/tmp/central/multi_v3.db' if os.path.exists('/tmp/central/multi_v3.db') else 'multi_v3.db')

def norm(s):
    s = (s or '').strip()
    s = re.sub(r'^(نادى|نادي)\s+', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s)

def main(argv):
    days = 30
    only_match = None
    span_all = '--all' in argv
    if '--days' in argv: days = int(argv[argv.index('--days') + 1])
    if '--match' in argv: only_match = int(argv[argv.index('--match') + 1])

    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    q = """select m.id,m.match_date,m.score_a,m.score_b,m.team_a_id,m.team_b_id,m.is_walkover,
                  m.venue_id,m.result_missing,ta.name_ar na,tb.name_ar nb,t.name_ar tn
           from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
           left join tournaments t on t.id=m.tournament_id
           where m.status='finished' and m.score_a is not null and m.score_b is not null"""
    args = []
    if only_match is not None:
        q += " and m.id=?"
        args.append(only_match)
    elif not span_all:
        since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
        q += " and m.match_date>=?"
        args.append(since)
    rows = db.execute(q + " order by m.match_date", args).fetchall()
    if not rows:
        print('مفيش نتايج في المدى ده.'); return 0

    # team season record over ALL finished matches (not only the window) for the strength checks
    rec = {}
    for r in db.execute("select team_a_id a,team_b_id b,score_a sa,score_b sb from matches where status='finished' and score_a is not null"):
        for me, opp, ms, os_ in ((r['a'], r['b'], r['sa'], r['sb']), (r['b'], r['a'], r['sb'], r['sa'])):
            d = rec.setdefault(me, {'p': 0, 'w': 0})
            d['p'] += 1
            if ms > os_: d['w'] += 1
    # club of each team, to know a team's own venue
    club = {r['id']: r['club_id'] for r in db.execute("select id,club_id from teams")}
    venue_club = {}
    try:
        for r in db.execute("select venue_id,club_id from club_venues"):
            venue_club.setdefault(r['venue_id'], set()).add(r['club_id'])
    except sqlite3.OperationalError:
        pass

    pairs = {}
    for r in rows:
        pairs.setdefault(frozenset((r['team_a_id'], r['team_b_id'])), []).append(r)

    out = []
    def add(kind, r, why):
        out.append((kind, r, why))

    for r in rows:
        sa, sb = r['score_a'], r['score_b']
        lo, hi = min(sa, sb), max(sa, sb)
        # 6) walkover consistency
        if (sa, sb) in [(20, 0), (0, 20)] and not r['is_walkover']:
            add('WO', r, '20-0 من غير علامة انسحاب')
        if r['is_walkover'] and (sa, sb) not in [(20, 0), (0, 20)]:
            add('WO', r, 'متعلّم انسحاب بأرقام %d-%d' % (sa, sb))
        # 4) strong team losing big at its own venue
        own = venue_club.get(r['venue_id'], set()) if r['venue_id'] else set()
        for me, opp, ms, os_, nm, onm in ((r['team_a_id'], r['team_b_id'], sa, sb, r['na'], r['nb']),
                                          (r['team_b_id'], r['team_a_id'], sb, sa, r['nb'], r['na'])):
            d = rec.get(me, {'p': 0, 'w': 0})
            wr = d['w'] / d['p'] if d['p'] else 0
            if ms < os_ and d['p'] >= 3:
                margin = os_ - ms
                if own and club.get(me) in own and wr >= 0.55 and margin >= 25:
                    add('HOME', r, '%s خسر %d-%d على ملعبه ونسبة فوزه %.0f%%' % (nm, ms, os_, wr * 100))
                elif wr >= 0.6 and margin >= 30:
                    add('STRONG', r, '%s نسبة فوزه %.0f%% وخسر بفارق %d' % (nm, wr * 100, margin))
            if d['p'] and d['w'] > d['p']:
                add('RECORD', r, '%s فاز أكتر من عدد ماتشاته' % nm)
    # 1/2/7) same pairing twice
    for key, rs in pairs.items():
        if len(rs) < 2: continue
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                a, b = rs[i], rs[j]
                # orient b into a's team order
                if b['team_a_id'] == a['team_a_id']:
                    bsa, bsb = b['score_a'], b['score_b']
                else:
                    bsa, bsb = b['score_b'], b['score_a']
                if (a['score_a'], a['score_b']) == (bsa, bsb) and \
                   {a['score_a'], a['score_b']} != {bsa, bsb}:
                    add('MIRROR', a, 'نفس النتيجة معكوسة في %s (%d-%d مقابل %d-%d)' %
                        (b['id'], a['score_a'], a['score_b'], b['score_a'], b['score_b']))
                elif (a['score_a'], a['score_b']) == (bsb, bsa) and a['score_a'] != a['score_b']:
                    add('REVERSED_PAIR', a, 'الفرق اتحول بالكامل: %d-%d ثم %d-%d (%s)' %
                        (a['score_a'], a['score_b'], b['score_a'], b['score_b'], b['id']))
                else:
                    da = a['score_a'] - a['score_b']
                    db_ = bsa - bsb
                    if da * db_ < 0 and abs(da) >= 12 and abs(db_) >= 12:
                        add('FLIP', a, 'الفايز اختلف: %d-%d ثم %d-%d (%s)' %
                            (a['score_a'], a['score_b'], b['score_a'], b['score_b'], b['id']))

    # de-dup by (kind, match id)
    seen = set(); uniq = []
    for k, r, w in out:
        if (k, r['id']) in seen: continue
        seen.add((k, r['id'])); uniq.append((k, r, w))

    print('فحص الأمان — %d ماتش، %d ملاحظة مشكوك فيها' % (len(rows), len(uniq)))
    if only_match is not None:
        print('(فحص بعد إدخال الماتش %d)' % only_match)
    for k, r, w in sorted(uniq, key=lambda x: (x[0], x[1]['match_date'])):
        print(' %-12s m-%d %s | %s %d-%d %s | %s' %
              (k, r['id'], r['match_date'], r['na'], r['score_a'], r['score_b'], r['nb'], w))
    if uniq:
        print('\nمفيش أي تعديل اتعمل. القايمة دي للمراجعة والقرار.')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
