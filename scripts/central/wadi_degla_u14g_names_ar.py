# -*- coding: utf-8 -*-
"""Arabic spellings for the 20 Latin names of Wadi Degla Maadi U14 girls (Cairo Region finals).

Owner decision via Main (26 Dec 2026): the list sat unanswered since 25 Dec, so publish the proposed
spellings, except the four names still unconfirmed (Karol Elbey / Jana / Sofeya / Seila) which stay
Latin until the owner confirms them.

Writes players.full_name_ar (scoped to team 21, tournament 3) and keeps the authoritative map in
data/player-names-ar.json so every later table uses the same spelling.

Usage: wadi_degla_u14g_names_ar.py [--apply]
"""
import glob, io, json, os, re, sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
HERE = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(HERE, '..', '..', 'data', 'player-names-ar.json')

TEAM_ID = 21        # وادي دجلة المعادي
TOURNAMENT_ID = 3   # نهائيات منطقة القاهرة تحت ١٤

# confirmed spellings (16). The four unconfirmed names are deliberately absent.
MAP = {
    'Karol Mostafa': 'كارول مصطفى',
    'Sama Ahmed': 'سما أحمد',
    'Retal Mohamed': 'ريتال محمد',
    'Layan Sherif': 'ليان شريف',
    'Farida Said': 'فريدة سعيد',
    'Alma Ahmed': 'ألما أحمد',
    'Yara Hisham': 'يارا هشام',
    'Laila Nour': 'ليلى نور',
    'Retal Sayed': 'ريتال سيد',
    'Rahaf Mostafa': 'رهف مصطفى',
    'Lara Mohamed': 'لارا محمد',
    'Rodaina Khaled': 'رودينا خالد',
    'Saja Hisham': 'سجى هشام',
    'Farida Mohamed': 'فريدة محمد',
    'Rodaina Hussien': 'رودينا حسين',
    'Farida ElSaeid': 'فريدة السعيد',
}

con = sqlite3.connect(DB)
cur = con.cursor()
changed = 0
for en, ar in MAP.items():
    rows = cur.execute(
        """select p.id, p.full_name_ar from players p join rosters r on r.player_id = p.id
           where p.full_name_en = ? and r.team_id = ? and r.tournament_id = ?""",
        (en, TEAM_ID, TOURNAMENT_ID)).fetchall()
    if not rows:
        print('MISS %-18s (no roster row for team %d / tournament %d)' % (en, TEAM_ID, TOURNAMENT_ID))
        continue
    for pid, old in rows:
        if (old or '').strip() == ar:
            print('ok   %-18s -> %s (already)' % (en, ar))
            continue
        print('set  %-18s %s -> %s (player %d)' % (en, old, ar, pid))
        if APPLY:
            cur.execute('update players set full_name_ar = ? where id = ?', (ar, pid))
            changed += 1

def patch_pages(en, ar):
    """Arabic pages only: show the Arabic spelling, keep the Latin one as alternateName in JSON-LD.

    The pages are rewritten in place (never regenerated) so the promo banner and share row that later
    build steps add are left untouched.
    """
    files = [f for f in glob.glob(os.path.join(ROOT, 'p', 'player-wadi-degla-u14g-*.html'))
             if en in io.open(f, encoding='utf8').read()]
    for extra in ('p/wadi-degla-u14g-finals-stats.html', 'p/gezira-u14g-finals-stats.html'):
        p = os.path.join(ROOT, extra)
        if os.path.exists(p) and en in io.open(p, encoding='utf8').read():
            files.append(p)
    for p in files:
        src = io.open(p, encoding='utf8').read()
        out = src.replace(en, ar)
        out = out.replace('"alternateName":"%s"' % ar, '"alternateName":"%s"' % en)
        out = out.replace('"alternateName": "%s"' % ar, '"alternateName": "%s"' % en)
        if out != src:
            print('   page: %s' % os.path.relpath(p, ROOT))
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(out)

for en, ar in MAP.items():
    patch_pages(en, ar)

if APPLY:
    con.commit()
    # keep the authoritative map file in step
    data = json.load(io.open(MAP_PATH, encoding='utf8'))
    added = 0
    for en, ar in MAP.items():
        if data.get(en) != ar:
            data[en] = ar
            added += 1
    if added:
        io.open(MAP_PATH, 'w', encoding='utf8').write(
            json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print('players updated:', changed, '| map entries added/updated:', added)
else:
    print('(dry run — pass --apply)')
