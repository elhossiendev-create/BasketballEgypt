"""One place for the label a match shows in its result column.

Every generator that prints a match status imports from here, so the wording
stays the same across the site and only changes in one file.

Owner rules (9 Dec 2026):
  - a match that was played and has no score yet shows "اتلعبت" / "Played"
  - any other match whose date has passed with no result shows
    "بدون نتيجة مسجلة" / "No result recorded" (true whether it was played or postponed)
  - a match still to come shows "لم تُلعب بعد" / "Not played yet"
  - scores are never guessed
"""
import datetime

PLAYED_AR = '\u0627\u062a\u0644\u0639\u0628\u062a'
PLAYED_EN = 'Played'
NORESULT_AR = 'النتيجة غير مسجلة'
NORESULT_EN = 'No result recorded'
SCHED_AR = 'مباراة قادمة'
SCHED_EN = 'Not played yet'
POST_AR = 'مؤجل'
POST_EN = 'Postponed'
CANC_AR = '\u0645\u0644\u063a\u0627\u0629'
CANC_EN = 'Cancelled'

ALL_LABELS = (PLAYED_AR, PLAYED_EN, NORESULT_AR, NORESULT_EN, SCHED_AR, SCHED_EN, POST_AR, POST_EN, CANC_AR, CANC_EN)
PAST_LABELS = (PLAYED_AR, PLAYED_EN, NORESULT_AR, NORESULT_EN)


def today():
    return datetime.date.today().isoformat()


def state_label(status, match_date=None, has_score=False, en=False, today_str=None):
    """Label for the result cell. Returns None when the caller should print the score."""
    if status == 'finished':
        if has_score:
            return None
        return PLAYED_EN if en else PLAYED_AR
    if status == 'postponed':
        return POST_EN if en else POST_AR
    if status == 'cancelled':
        return CANC_EN if en else CANC_AR
    t = today_str or today()
    if match_date and str(match_date)[:10] < t:
        return NORESULT_EN if en else NORESULT_AR
    return SCHED_EN if en else SCHED_AR


# ---------------------------------------------------------------------------
# Single source of truth for a match's state, score and winner (owner via Main,
# 15 Dec 2026: every page must read the same state, computed once).
# The DB view v_match_state computes has_score/winner in SQL; this module is the
# Python face of it so generators never re-derive a state on their own.
# ---------------------------------------------------------------------------
WCHK = ('<i class="wchk" style="color:#0B7A3B!important;font-style:normal;'
        'font-weight:900!important;margin-inline-start:3px">\u2713</i>')
WIN_STYLE = 'position:relative;z-index:2;color:#0B7A3B!important;font-weight:800!important'

LABELS = {
    'ar': dict(up='\u0642\u0627\u062f\u0645\u0629', fin='\u0627\u0646\u062a\u0647\u062a',
               pst='\u0645\u0624\u062c\u0644\u0629', can='\u0645\u0644\u063a\u064a\u0629',
               fo='\u0641\u0648\u0631\u0641\u064a\u062a', nos='\u0627\u0646\u062a\u0647\u062a \u2014 \u0627\u0644\u0646\u062a\u064a\u062c\u0629 \u0645\u0634 \u0645\u062a\u0627\u062d\u0629'),
    'en': dict(up='Upcoming', fin='Final', pst='Postponed', can='Cancelled', fo='Forfeit',
               nos='Final - result unavailable'),
    'fr': dict(up='\u00c0 venir', fin='Termin\u00e9', pst='Report\u00e9', can='Annul\u00e9', fo='Forfait',
               nos='Termin\u00e9 - r\u00e9sultat indisponible'),
}


def state(status, score_a=None, score_b=None, is_walkover=0, match_date=None, lang='ar', today_str=None):
    """Canonical state of one match. Nothing here guesses: no score, no winner."""
    has_score = status == 'finished' and score_a is not None and score_b is not None
    if status == 'cancelled':
        st = 'cancelled'
    elif status == 'postponed':
        st = 'postponed'
    elif has_score:
        st = 'walkover' if is_walkover else 'finished'
    else:
        t = today_str or today()
        st = 'no-result' if (match_date and str(match_date)[:10] < t) else 'upcoming'
    winner = None
    if has_score and score_a != score_b:
        winner = 'a' if score_a > score_b else 'b'
    return dict(state=st, has_score=has_score, score_a=score_a, score_b=score_b,
                winner=winner, label=LABELS.get(lang, LABELS['ar'])[
                    {'upcoming': 'up', 'finished': 'fin', 'walkover': 'fo', 'postponed': 'pst',
                     'cancelled': 'can', 'no-result': 'nos'}[st]])


def mark(html, on):
    """Give a team link the winner treatment (green + check) or leave it alone."""
    if not on:
        return html
    h = html.replace('style="position:relative;z-index:2"', 'style="%s"' % WIN_STYLE, 1)
    return h + WCHK
