# -*- coding: utf-8 -*-
"""Tournament 87 carried a stage label in its name («دوري المرتبط - سيدات - دور الـ8»), so every card
printed "دور الثمانية" for the women's league FINAL. The official platform names the competition
"Egypt Martabet League Women", and its final stage is «الدور النهائي».

Owner (via Main, 26 Dec 2026): the card must not carry «دور الثمانية». The match itself is real
(platform: final, Sat 26 Dec 2026, 8:00 PM, Hassan Mostafa) so it stays; only the name is fixed.

Usage: fix_murtabit_women_name.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TID = 87
OLD = 'دوري المرتبط - سيدات - دور الـ8'
NEW = 'دوري المرتبط سيدات'


def main(apply_):
    c = sqlite3.connect(DB)
    row = c.execute("select name_ar from tournaments where id=?", (TID,)).fetchone()
    if not row:
        return print('tournament %d not found' % TID) or 1
    if row[0] == NEW:
        print('already named %s' % NEW)
        return 0
    print('%s -> %s' % (row[0], NEW))
    if apply_:
        c.execute("update tournaments set name_ar=? where id=?", (NEW, TID))
        c.commit()
        print('renamed')
    return 0


if __name__ == '__main__':
    sys.exit(main('--apply' in sys.argv))
