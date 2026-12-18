# -*- coding: utf-8 -*-
"""One importance rule for match lists: seniors first, then regional finals, then youth by age."""

SENIOR_WORDS = ('السوبر', 'الممتاز', 'المرتبط', 'الكأس', 'كأس مصر')

def _txt(*vals):
    return ' '.join(v for v in vals if v)

def rank(catg='', tournament='', stage='', age='', date='', time=''):
    """catg: رجال/سيدات/شباب/شابات/ناشئين/ناشئات; age: max age as text"""
    """Return a sort key: lower is more important."""
    t = _txt(tournament, stage)
    if catg in ('رجال', 'سيدات') or any(w in t for w in SENIOR_WORDS):
        tier = 0
    elif 'نهائي' in (stage or '') or 'النهائيات' in (stage or ''):
        tier = 1
    else:
        tier = 2
    try:
        a = int(str(age))
    except Exception:
        a = 0
    return (tier, -a, date or '', time or '')
