# -*- coding: utf-8 -*-
"""One importance rule for match lists: seniors first, then regional finals, then youth by age."""

SENIOR_WORDS = ('السوبر', 'الممتاز', 'المرتبط', 'الكأس', 'كأس مصر')

def _txt(*vals):
    return ' '.join(v for v in vals if v)

def rank(catg='', tournament='', stage='', age='', date='', time=''):
    """catg: رجال/سيدات/شباب/شابات/ناشئين/ناشئات; age: max age as text"""
    """Return a sort key: lower is more important."""
    t = _txt(tournament, stage)
    sub = 0
    if catg in ('رجال', 'سيدات') or any(w in t for w in SENIOR_WORDS):
        tier = 0
        if 'السوبر' in t and 'المصري' in t:
            sub = 5          # the Super Cup itself ranks below the league
        elif 'السوبر' in t:
            sub = 0          # Super League (men/women)
        elif 'الممتاز ب' in t:
            sub = 2
        elif 'الممتاز' in t:
            sub = 1
        elif 'المرتبط' in t:
            sub = 3
        elif 'كأس' in t:
            sub = 4
        else:
            sub = 6          # First Division and other senior competitions
    elif 'نهائي' in (stage or '') or 'النهائيات' in (stage or ''):
        tier = 1
    else:
        tier = 2
    try:
        a = int(str(age))
    except Exception:
        a = 0
    return (tier, sub, -a, date or '', time or '')
