# -*- coding: utf-8 -*-
"""سطر واحد لنتيجة ماتش — إدخال مضمون، مفيش تخمين.

الصيغة الوحيدة المقبولة:
    الفريق الأول <أسكور> - <أسكور> الفريق التاني
مثال:
    الأهلي ٧٢ - ٥٤ الزمالك

الكود بيقرا السطر بالترتيب: اسم، رقم، شرطة، رقم، اسم. الاتجاه ثابت ومش قابل
للتخمين: الرقم الأول للفريق اللي اسمه قبل الشرطة، والتاني للفريق اللي بعدها.
أي سطر مش بالشكل ده بالظبط بيترفض ومكتوب السبب.

الاستخدام:
    python3 scripts/score_line.py "الأهلي ٧٢ - ٥٤ الزمالك"            # معاينة بس (مفيش كتابة)
    python3 scripts/score_line.py "الأهلي ٧٢ - ٥٤ الزمالك" --confirm   # يكتب فعلاً
خيارات: --date YYYY-MM-DD و/أو --tournament <id أو جزء من الاسم> لتحديد الماتش
        (لما نفس الأسماء تتكرر في أكتر من بطولة، زي بنين وبنات).

كل محاولة (مقبولة أو مرفوضة) تتسجل في اللوج: السطر الأصلي، اللي اتسجل، التاريخ.
بعد أي كتابة بيشتغل فحص الأمان تلقائيًا (scripts/audit_results.py).
"""
import json, os, re, sqlite3, subprocess, sys, datetime

DB = os.environ.get('MULTI_DB') or ('/tmp/central/multi_v3.db' if os.path.exists('/tmp/central/multi_v3.db') else 'multi_v3.db')
LOG = '/tmp/central/score_line.log.jsonl'
AR = '٠١٢٣٤٥٦٧٨٩'
FA = '۰۱۲۳۴۵۶۷۸۹'
NUM = '0-9' + AR + FA

def to_ascii_digits(s):
    out = []
    for ch in s:
        if ch in AR: out.append(str(AR.index(ch)))
        elif ch in FA: out.append(str(FA.index(ch)))
        else: out.append(ch)
    return ''.join(out)

def norm(s):
    if not s: return ''
    s = to_ascii_digits(s.strip())
    s = re.sub(r'^(نادى|نادي)\s+', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\(\)\[\]\.\,،]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

LINE_RE = re.compile(r'^\s*(.+?)\s+([' + NUM + r']+)\s*[-–—]\s*([' + NUM + r']+)\s+(.+?)\s*$')

def parse(line):
    """returns (a_name, sa, sb, b_name) or raises ValueError with the reason"""
    raw = line.strip()
    if not raw:
        raise ValueError('السطر فاضي')
    if not re.search(r'[' + NUM + r']', raw):
        raise ValueError('مفيش أرقام في السطر')
    if not re.search(r'[-–—]', raw):
        raise ValueError('الشرطة ناقصة — لازم يكون فيه رقم - رقم في النص')
    m = LINE_RE.match(raw)
    if not m:
        raise ValueError('السطر مش بالشكل: الفريق الأول <أسكور> - <أسكور> الفريق التاني')
    a, sa, sb, b = m.group(1).strip(), m.group(2), m.group(3), m.group(4).strip()
    if not a or not b:
        raise ValueError('اسم فريق ناقص')
    if re.search(r'[' + NUM + r']', a) or re.search(r'[' + NUM + r']', b):
        raise ValueError('في رقم جوه اسم الفريق — راجع السطر')
    return a, int(to_ascii_digits(sa)), int(to_ascii_digits(sb)), b

def find_team(cur, name):
    """exact match first, then prefix. returns (team_id, name) or raises"""
    n = norm(name)
    rows = cur.execute("select id,name_ar from teams").fetchall()
    exact = [(i, nm) for i, nm in rows if norm(nm) == n]
    if len(exact) == 1: return exact[0]
    if len(exact) > 1:
        raise ValueError('اسم الفريق «%s» متطابق مع أكتر من فريق: %s — حدده بالاسم الكامل'
                         % (name, '، '.join(sorted({nm for _, nm in exact}))))
    pref = [(i, nm) for i, nm in rows if norm(nm).startswith(n + ' ') or norm(nm) == n]
    if len(pref) == 1: return pref[0]
    if len(pref) > 1:
        raise ValueError('اسم الفريق «%s» مش محدد، فيه أكتر من احتمال: %s — اكتب الاسم كامل'
                         % (name, '، '.join(sorted({nm for _, nm in pref}))))
    raise ValueError('اسم الفريق «%s» مش موجود في الداتابيز' % name)

def find_match(cur, a_id, b_id, want_date=None, want_t=None):
    q = """select m.id,m.match_date,m.status,m.score_a,m.score_b,m.team_a_id,m.team_b_id,
                  t.name_ar tn,s.name_ar sn
           from matches m left join tournaments t on t.id=m.tournament_id
           left join stages s on s.id=m.stage_id
           where ((m.team_a_id=? and m.team_b_id=?) or (m.team_a_id=? and m.team_b_id=?))
             and m.status!='cancelled'"""
    args = [a_id, b_id, b_id, a_id]
    if want_date:
        q += " and m.match_date=?"; args.append(want_date)
    if want_t:
        q += " and (t.id=? or t.name_ar like ?)"; args += [want_t, '%' + want_t + '%']
    rows = cur.execute(q + " order by m.match_date", args).fetchall()
    if not rows:
        raise ValueError('مفيش ماتش مسجل بين الفريقين%s' % (' في تاريخ ' + want_date if want_date else ''))
    sched = [r for r in rows if r[2] == 'scheduled']
    if len(sched) == 1: return sched[0]
    if len(sched) > 1:
        raise ValueError('فيه أكتر من ماتش مجدول بين الفريقين — حدد بـ --tournament:\n%s'
                         % '\n'.join('   %s | %s | %s | %s' % (r[0], r[1], r[7], r[8]) for r in sched))
    if len(rows) == 1: return rows[0]
    raise ValueError('الماتشات دي كلها خلصت (%s) — محتاج --date أو تصريح صريح'
                     % '، '.join('%s %s' % (r[0], r[1]) for r in rows))

def log(rec):
    rec['ts'] = datetime.datetime.now().isoformat(timespec='seconds')
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 2
    line = argv[0]
    confirm = '--confirm' in argv or '-y' in argv
    want_date = argv[argv.index('--date') + 1] if '--date' in argv else None
    want_t = argv[argv.index('--tournament') + 1] if '--tournament' in argv else None
    if want_date and not re.match(r'^\d{4}-\d{2}-\d{2}$', want_date):
        print('مرفوض: التاريخ لازم يكون YYYY-MM-DD'); log({'line': line, 'result': 'rejected', 'reason': 'bad date'}); return 1
    db = sqlite3.connect(DB); cur = db.cursor()
    try:
        a, sa, sb, b = parse(line)
        a_id, a_nm = find_team(cur, a)
        b_id, b_nm = find_team(cur, b)
        if a_id == b_id:
            raise ValueError('نفس الفريق في الطرفين')
        m = find_match(cur, a_id, b_id, want_date, want_t)
        mid, mdate, mstatus, dba, dbb, ta, tb, tname, sname = m
        # orient to the DB's team order, never by guessing
        if ta == a_id: fa, fb = sa, sb
        else: fa, fb = sb, sa
        if mstatus == 'finished' and (dba, dbb) == (fa, fb):
            print('متسجل خلاص بنفس النتيجة: %s %d ضد %s %d (%s)' % (a_nm, sa, b_nm, sb, mid))
            log({'line': line, 'match': mid, 'result': 'already'})
            return 0
        if mstatus == 'finished' and (dba, dbb) != (fa, fb):
            raise ValueError('الماتش متسجل بنتيجة تانية: %s %d - %d %s. مش هتكتب فوقها من غير قرار'
                             % (a_nm, dba, dbb, b_nm))
        wo = 1 if (fa, fb) in [(20, 0), (0, 20)] else 0
        print('هيتسجل: %s %d ضد %s %d' % (a_nm, sa, b_nm, sb))
        print('  الماتش: %s | البطولة: %s | المرحلة: %s | التاريخ: %s' % (mid, tname, sname, mdate))
        print('  الاتجاه في الداتابيز: %s %d - %d %s%s' % (
            cur.execute("select name_ar from teams where id=?", (ta,)).fetchone()[0], fa,
            fb, cur.execute("select name_ar from teams where id=?", (tb,)).fetchone()[0],
            '  [انسحاب 20-0]' if wo else ''))
        if not confirm:
            print('\nمعاينة بس — مفيش كتابة. أضف --confirm للتسجيل.')
            log({'line': line, 'match': mid, 'result': 'preview', 'would': [a_nm, sa, sb, b_nm]})
            return 0
        note = '[score_line] %s => %s %d - %d %s' % (line.strip(), a_nm, sa, sb, b_nm)
        cur.execute("""update matches set status='finished', score_a=?, score_b=?, is_walkover=?,
                       notes=case when notes is null or notes='' then ? else notes||' | '||? end
                       where id=?""", (fa, fb, wo, note, note, mid))
        db.commit()
        print('تم التسجيل: %s' % mid)
        log({'line': line, 'match': mid, 'result': 'written', 'db': [ta, fa, fb, tb],
             'tournament': tname, 'stage': sname, 'date': mdate})
    except ValueError as e:
        print('مرفوض: %s' % e)
        log({'line': line, 'result': 'rejected', 'reason': str(e)})
        return 1
    # safety net after every write
    ap = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audit_results.py')
    if os.path.exists(ap):
        sys.stdout.flush()
        print('\n--- فحص الأمان ---')
        subprocess.call([sys.executable, ap, '--match', str(mid)])
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
