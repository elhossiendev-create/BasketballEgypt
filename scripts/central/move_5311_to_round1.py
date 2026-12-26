# -*- coding: utf-8 -*-
"""نقل ماتش سموحة 97–36 الاتحاد (١٧/١٢) لمرحلته الصح.

شيت اللجنة (درايف «نتائج موسم 2026-2027» → 14بنات.xlsx، تاب «النهائيات») بيحط الماتش ده
ضمن الدورة المجمعة الأولى (٦ ماتشات، ١٧–١٩/١٢). في القاعدة كان في مرحلة منفصلة
«الدور النهائي» (282) فيها ماتش واحد، وده اللي كان بيخلي ترتيب سموحة ٥–٠ بدل ٦–٠.

قرار المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): انقله. السكربت idempotent.

Usage: move_5311_to_round1.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
MID, FROM_STAGE, TO_STAGE = 5311, 282, 288

con = sqlite3.connect(DB)
c = con.cursor()
row = c.execute('SELECT stage_id, match_date, score_a, score_b FROM matches WHERE id=?', (MID,)).fetchone()
print('match %d: stage %s -> %s (%s, %s-%s)' % (MID, row[0], TO_STAGE, row[1], row[2], row[3]))
if row[0] == TO_STAGE:
    print('already in the right stage')
elif APPLY:
    c.execute('UPDATE matches SET stage_id=? WHERE id=?', (TO_STAGE, MID))
    left = c.execute('SELECT COUNT(*) FROM matches WHERE stage_id=?', (FROM_STAGE,)).fetchone()[0]
    con.commit()
    print('moved; stage %d now has %d match(es)' % (FROM_STAGE, left))
else:
    print('dry run')
