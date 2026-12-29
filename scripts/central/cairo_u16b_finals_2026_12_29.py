# -*- coding: utf-8 -*-
"""Owner's items of 29 Dec 2026 for Cairo U16 boys finals:

  a) the boys records of «مدينة نصر (ب)» and «هليوبوليس (ب)» (the ones in the DB are girls' teams),
     with the poster result Madinat Nasr (B) 36-48 Heliopolis (B) in the «دور النخبة» stage;
  b) the official stat sheet الجزيرة 58-90 الأهلي: stored on the existing fixture of that day and
     written as team totals, the only rows the sheet carries.

Idempotent. Usage: cairo_u16b_finals_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOURN, ELITE = 5, 340      # منطقة القاهرة ناشئين ١٦ — مرحلة دور النخبة
DATE = '2026-12-29'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def club_id(name):
    r = c.execute('select id from clubs where name_ar=?', (name,)).fetchone()
    return r['id'] if r else None


def boys_team(name, club):
    """The boys record of a name that currently exists only as a girls' team."""
    r = c.execute("""select t.id from teams t join clubs c2 on c2.id=t.club_id
                     where t.name_ar=? and c2.name_ar=? order by t.id desc limit 1""", (name, club)).fetchone()
    if r:
        return r['id']
    cid = club_id(club)
    print('TEAM +', name, '(club', cid, ')')
    if APPLY:
        return c.execute('insert into teams(club_id,name_ar) values(?,?)', (cid, name)).lastrowid
    return None


NASR_B = boys_team('مدينة نصر (ب)', 'مدينة نصر')
HELIO_B = boys_team('هليوبوليس (ب)', 'هليوبوليس')

row = c.execute('select id from matches where match_date=? and team_a_id=? and team_b_id=?',
                (DATE, NASR_B, HELIO_B)).fetchone() if (NASR_B and HELIO_B) else None
if row:
    print('EXISTS fixture', row['id'])
elif NASR_B and HELIO_B:
    print('ADD', DATE, 'مدينة نصر (ب) 36 - 48 هليوبوليس (ب)')
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes,sheet_verified)
                     values(?,?,?,?,?,36,48,'finished',0,0,1,?,1)""",
                  (TOURN, ELITE, DATE, NASR_B, HELIO_B,
                   'نتيجة من بوستر رسمي لنهائيات منطقة القاهرة ٢٩ ديسمبر ٢٠٢٦ (مرحلة تحت ١٦ ناشئين) — أرسله المالك'))

# b) the stat sheet on the existing Al Ahly x Gezira fixture of the same day
m = c.execute("""select m.id, m.team_a_id a, m.team_b_id b from matches m
                 where m.tournament_id=? and m.match_date=? and m.team_a_id in (101,102) and m.team_b_id in (101,102)""",
              (TOURN, DATE)).fetchone()
if not m:
    print('no Ahly x Gezira fixture on', DATE)
else:
    print('sheet match', m['id'], 'A', m['a'], 'B', m['b'])
    if APPLY:
        c.execute("update matches set score_a=90, score_b=58, status='finished', result_missing=0, "
                  "notes=coalesce(notes,'')||' — كشف إحصائي رسمي (نهائيات القاهرة تحت ١٦ ناشئين): الأهلي ٩٠ – ٥٨ الجزيرة' "
                  "where id=?", (m['id'],))
        # team totals exactly as the sheet prints them
        SHEET = {m['a']: dict(pts=90, fgm=30, fga=69, ast=17, trb=46, p3m=7, p3a=21),
                 m['b']: dict(pts=58, fgm=19, fga=58, ast=11, trb=43, p3m=2, p3a=17)}
        for tid, v in SHEET.items():
            ex = c.execute("select id from box_scores where match_id=? and team_id=? and row_type='totals'",
                           (m['id'], tid)).fetchone()
            if ex:
                print('totals exist', tid)
                continue
            print('TOTALS', tid, v)
            c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,name_ar,fgm,fga,ast,trb,p3m,p3a,pts)
                         values(?,?,'totals',999,'المجموع',?,?,?,?,?,?,?)""",
                      (m['id'], tid, v['fgm'], v['fga'], v['ast'], v['trb'], v['p3m'], v['p3a'], v['pts']))
        ex = c.execute('select 1 from box_match_meta where match_id=?', (m['id'],)).fetchone()
        if not ex:
            c.execute("insert into box_match_meta(match_id,source_note) values(?,?)",
                      (m['id'], 'كشف إحصائي رسمي لنهائيات منطقة القاهرة تحت ١٦ ناشئين — أرسله المالك ٢٩ ديسمبر ٢٠٢٦'))
if APPLY:
    c.commit()
