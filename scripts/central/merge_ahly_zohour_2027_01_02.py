# -*- coding: utf-8 -*-
"""دمج سجلات الأهلي والزهور في بطولات القاهرة (قرار المالك عبر Main، ٢ يناير ٢٠٢٧).

«مافيش الزهور أو الاهلي أ أو ب» — فريق واحد لكل واحد منهم:
  الاهلي (أ) 101 + الاهلي (ب) 95  → «الأهلي»
  الزهور (أ) 107 + الزهور (ب) 98  → «الزهور»
«الزهور التجمع» (187) فرع تاني ومش بنلمسه، و«الشمس (ب)» تفضل زي ما هي.
كل الماتشات والجداول والسجلات بتتنقل للسجل الباقي (101 و107) — مفيش ماتش بيتلغي.
idempotent: لو السجل القديم مش موجود بيعدي.
Usage: merge_ahly_zohour_2027_01_02.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
PAIRS = [(95, 101, 'الأهلي', 'Al Ahly'), (98, 107, 'الزهور', 'Zohour')]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
refs = {}
for t in tabs:
    cols = [d[1] for d in c.execute('PRAGMA table_info(%s)' % t)]
    for col in cols:
        if col in ('team_id', 'team_a_id', 'team_b_id'):
            refs.setdefault(t, []).append(col)

report = {}
for old, new, name_ar, name_en in PAIRS:
    if not c.execute('select 1 from teams where id=?', (old,)).fetchone():
        print('team %s already merged' % old); continue
    moved = {}
    for t, cols in refs.items():
        for col in cols:
            n = c.execute('select count(*) from %s where %s=?' % (t, col), (old,)).fetchone()[0]
            if not n:
                continue
            if APPLY:
                # صفوف مفتاحية مكررة (نفس المجموعة/البطولة) بتتشال قبل النقل
                if t == 'tournament_teams':
                    c.execute('delete from tournament_teams where team_id=? and tournament_id in (select tournament_id from tournament_teams where team_id=?)', (old, new))
                elif t == 'group_teams':
                    c.execute('delete from group_teams where team_id=? and group_id in (select group_id from group_teams where team_id=?)', (old, new))
                elif t == 'standings':
                    c.execute('delete from standings where team_id=? and group_id in (select group_id from standings where team_id=?)', (old, new))
                elif t == 'team_page_link':
                    c.execute('delete from team_page_link where team_id=? and lang in (select lang from team_page_link where team_id=?)', (old, new))
                c.execute('update %s set %s=? where %s=?' % (t, col, col), (new, old))
            moved['%s.%s' % (t, col)] = n
    if APPLY:
        c.execute('update teams set name_ar=?, name_en=? where id=?', (name_ar, name_en, new))
        c.execute('delete from teams where id=?', (old,))
    report[old] = moved

if APPLY:
    c.commit()
print('merge ahly/zohour:', {k: sum(v.values()) for k, v in report.items()})
for k, v in report.items():
    print(' team', k, v)
