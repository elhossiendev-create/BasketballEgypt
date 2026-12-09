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
NORESULT_AR = '\u0628\u062f\u0648\u0646 \u0646\u062a\u064a\u062c\u0629 \u0645\u0633\u062c\u0644\u0629'
NORESULT_EN = 'No result recorded'
SCHED_AR = '\u0644\u0645 \u062a\u064f\u0644\u0639\u0628 \u0628\u0639\u062f'
SCHED_EN = 'Not played yet'
POST_AR = '\u0645\u0624\u062c\u0644\u0629'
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
