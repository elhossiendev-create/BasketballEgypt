#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Score on the Super Cup promo card (.cdb) of the home pages, read from the DB.

Source of truth: box_team_stats (q1..q4 per team) for the Super Cup match 2907.
Renders the cumulative score up to the last completed quarter, the leader marked,
and a small label under it (نهاية الشوط الأول / Half-time ...). Idempotent: the block
sits between <!--SCBOX--> and <!--/SCBOX-->; nothing happens while no quarter is stored.
The long date/venue line and the explanatory note are removed from the card, so the
card shows only the competition, the two teams and the score.
Usage: super_card_score.py [ROOT]
"""
import sqlite3, re, sys

MID = 2907
R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
db = sqlite3.connect('/tmp/central/multi_v3.db')
row = db.execute("select team_a_id,team_b_id,status,score_a,score_b from matches where id=%d" % MID).fetchone()
if not row:
    sys.exit()
ta, tb, st, sa, sb = row
qs = {}
for tid, q1, q2, q3, q4 in db.execute("select team_id,q1,q2,q3,q4 from box_team_stats where match_id=%d" % MID):
    qs[tid] = [q1, q2, q3, q4]
if ta not in qs or tb not in qs:
    sys.exit()
done = 0
for k in range(4):
    if qs[ta][k] is not None and qs[tb][k] is not None:
        done = k + 1
if not done:
    sys.exit()
a = sum(qs[ta][:done]); b = sum(qs[tb][:done])
AR_LBL = {1: 'نهاية الربع الأول', 2: 'نهاية الشوط الأول', 3: 'نهاية الربع الثالث', 4: 'النتيجة النهائية'}
EN_LBL = {1: 'End of the first quarter', 2: 'Half-time', 3: 'End of the third quarter', 4: 'Full time'}
GREEN = '#7BE0A6'


def box(lang):
    lead_a = a > b
    lead_b = b > a
    ca = GREEN if lead_a else '#fff'
    cb = GREEN if lead_b else '#fff'
    ta_name, tb_name = ('الأهلي', 'الزمالك') if lang == 'ar' else ('Al Ahly', 'Zamalek')
    la = ' style="color:%s;font-weight:900;font-size:19px"' % GREEN if lead_a else ' style="color:#fff;font-size:19px"'
    lb = ' style="color:%s;font-weight:900;font-size:19px"' % GREEN if lead_b else ' style="color:#fff;font-size:19px"'
    tick = ' ✓' if lead_b else ''
    tick_a = ' ✓' if lead_a else ''
    lbl = (AR_LBL if lang == 'ar' else EN_LBL)[done]
    champ = ''
    if done == 4:
        wn = tb_name if b > a else ta_name
        champ = ('<p class="ch" style="margin:6px 0 0;font-size:16px;font-weight:900;color:#FFD166">'
                 + ('🏆 %s بطل كأس السوبر المصري 2026/2027' % wn if lang == 'ar'
                    else '🏆 %s win the Egyptian Super Cup 2026/2027' % wn) + '</p>')
    return ('<!--SCBOX--><div class="tm" style="display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;margin:6px 0 2px">'
            '<a href="p/t-al-ahly.html"%s>%s</a>'
            '<b style="font-size:42px;line-height:1;color:%s;font-variant-numeric:tabular-nums">%d</b>'
            '<span style="color:#C9D4E0;font-size:26px">–</span>'
            '<b style="font-size:42px;line-height:1;color:%s;font-variant-numeric:tabular-nums">%d</b>'
            '<a href="p/t-tm-00524.html"%s>%s%s</a></div>'
            '<p class="wh" style="margin:8px 0 0;font-size:14px;font-weight:800;color:#DCE5EE">%s</p>'
            '%s<!--/SCBOX-->'
            % (la, ta_name + tick_a, ca, a, cb, b, lb, tb_name, tick, lbl, champ))


for f, lang in (('index.html', 'ar'), ('en/index.html', 'en')):
    p = R + '/' + f
    s = open(p, encoding='utf8').read()
    i = s.find('<div class="cdb" data-l="%s"' % lang)
    if i < 0:
        continue
    j = s.find('<div class="bsh">', i)
    if j < 0:
        continue
    seg = s[i:j]
    if 'super-men.html' not in s[i:i + 9000]:
        continue  # the card is showing another event now
    seg = re.sub(r'<!--SCBOX-->.*?<!--/SCBOX-->', box(lang), seg, flags=re.S)
    seg = re.sub(r'<div class="tm">.*?</div>', '', seg, count=1, flags=re.S)
    seg = re.sub(r'<p class="wh">.*?</p>', '', seg, count=1, flags=re.S)
    seg = re.sub(r'<p class="nt">.*?</p>', '', seg, count=1, flags=re.S)
    if '<!--SCBOX-->' not in seg:
        tg = re.search(r'<p class="tg">.*?</p>', seg, re.S)
        if tg:
            seg = seg.replace(tg.group(0), tg.group(0) + box(lang), 1)
    seg = seg.replace('<div class="cdb" data-l="%s"' % lang,
        '<div class="cdb" data-l="%s" style="background:linear-gradient(135deg,#16233a,#1B2A41 55%%,#2B4163);color:#fff;border-radius:16px;border-inline-start:6px solid #E8590C;padding:14px 16px;text-align:center;box-shadow:0 2px 10px rgba(0,0,0,.18)"' % lang, 1)
    s = s[:i] + seg + s[j:]
    open(p, 'w', encoding='utf8').write(s)
    print(f, 'score card', a, '-', b, AR_LBL[done] if lang == 'ar' else EN_LBL[done])
