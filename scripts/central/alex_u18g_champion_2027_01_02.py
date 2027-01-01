# -*- coding: utf-8 -*-
"""إسكندرية تحت ١٨ بنات: شيل الماتشين المكررين + إعلان سموحة بطلة (قرار المالك ١ يناير ٢٠٢٧).

المالك عبر Main: «شيلهم» — m-5978 نسخة من m-5948 و m-5979 نسخة من m-5960، وأعلن سموحة بطلة.
الترتيب النهائي المؤكد: ١ سموحة · ٢ الاتحاد السكندري · ٣ سبورتنج · ٤ الأوليمبي.
السكربت بياخد باك أب للداتابيز قبل الحذف، بيتأكد إن المكرر نسخة مطابقة (نفس الفريقين والنتيجة)،
بيحذف، بيعيد حساب جدول المجموعة 324، وبيكتب بلوك البطل على صفحة البطولة وصفحة المنطقة.
idempotent. Usage: alex_u18g_champion_2027_01_02.py [ROOT] [--apply]
"""
import html, io, os, re, shutil, sqlite3, subprocess, sys, datetime

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
T, G, CHAMP = 12, 324, 'سموحة'
DUP = {5978: 5948, 5979: 5960}
PAGES = [('p/c-alex-u18-girls.html', 'بطل منطقة الإسكندرية ناشئات تحت ١٨ سنة ٢٠٢٦/٢٠٢٧'),
         ('p/z-alexandria.html', 'بطل منطقة الإسكندرية ناشئات تحت ١٨ سنة ٢٠٢٦/٢٠٢٧'),
         ('p/st-236.html', 'بطل منطقة الإسكندرية ناشئات تحت ١٨ سنة ٢٠٢٦/٢٠٢٧')]
START, END = '<!--CHAMP:start-->', '<!--CHAMP:end-->'

if APPLY:
    bk = '/tmp/bk/multi_v3.before_dedup_u18g_%s.db' % datetime.datetime.now().strftime('%H%M%S')
    os.makedirs('/tmp/bk', exist_ok=True)
    shutil.copy2(DB, bk)
    print('backup', bk)

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
for dup, orig in DUP.items():
    d = c.execute('select * from matches where id=?', (dup,)).fetchone()
    o = c.execute('select * from matches where id=?', (orig,)).fetchone()
    if not d:
        print('m-%d already gone' % dup); continue
    if not o:
        print('KEEP m-%d: original m-%d missing' % (dup, orig)); continue
    same = (d['team_a_id'], d['team_b_id'], d['score_a'], d['score_b']) == (o['team_a_id'], o['team_b_id'], o['score_a'], o['score_b'])
    if not same:
        print('KEEP m-%d: not an identical copy of m-%d' % (dup, orig)); continue
    print('delete duplicate m-%d (copy of m-%d)' % (dup, orig))
    if APPLY:
        c.execute('delete from matches where id=?', (dup,))
if APPLY:
    c.execute('insert or replace into tournament_champion(tournament_id,champion) values(?,?)', (T, CHAMP))
    c.commit()
    subprocess.run([sys.executable, '/tmp/central/recompute_group_standings.py', str(G)], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(G)], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '236'], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/group_cards_rescore.py', ROOT, str(G)], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '236'], capture_output=True)
    for d in ('2026-12-28', '2026-12-29', '2027-01-01'):
        subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, d], capture_output=True)
    # بلوك البطل
    for rel, label in PAGES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('missing page', rel); continue
        s = io.open(p, encoding='utf8').read()
        block = (START + '<div style="background:#1B2A41;color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:12px 0;'
                 'font-size:17px;line-height:1.9">🏆 <b>%s:</b> %s</div>' % (html.escape(label), html.escape(CHAMP)) + END)
        if START in s and END in s:
            i = s.index(START); j = s.index(END) + len(END)
            new = s[:i] + block + s[j:]
        else:
            m = re.search(r"(<div class=['\"]nw[^'\"]*['\"][^>]*>)", s) or re.search(r"(<h1[^>]*>.*?</h1>)", s, re.S)
            if not m:
                print('no anchor in', rel); continue
            new = s[:m.end()] + block + s[m.end():]
        if new != s:
            io.open(p, 'w', encoding='utf8').write(new); print('champion block →', rel)
c.close()
