# -*- coding: utf-8 -*-
"""Which matches get their own page (owner decision via Main, 1 Jan 2027 — «موافق»).

Arabic page only; no English match pages at all. A match gets a page when it is one of:
  1. a final or a knockout tie: الدور النهائي · قبل النهائي · الفاصل · ربع النهائي (any tournament)
  2. one of the senior leagues: الممتاز رجال · الممتاز ب رجال · الممتاز/الأولى سيدات · الممتاز ب سيدات
     · الدرجة الأولى رجال · الدرجة الأولى سيدات (owner took the suggested reading)
  3. cup, super cup, continental or international competition
  4. a match the owner asked for a post/news about (MANUAL_IDS below, plus mk_match_pages_only.py runs)
Everything else lives in the tables, the day page and the stage page only.
Existing pages are never removed by this policy.
"""
import os, re

# ── MASTER SWITCH ─────────────────────────────────────────────────────────────
# owner via Main, 1 Jan 2027: «استني ماتعملش صفحات لحد ما اشوفلك حل» — NO new match
# pages at all until he says otherwise. Flip GENERATION_ENABLED back to True (or remove
# the flag file /tmp/central/NO_MATCH_PAGES) to resume; the policy below stays as it is.
GENERATION_ENABLED = False
FLAG_FILE = "/tmp/central/NO_MATCH_PAGES"


def generation_enabled():
    if os.path.exists(FLAG_FILE):
        return False
    return GENERATION_ENABLED

LEAGUE_TOURNAMENTS = {
    132,  # دوري أليانز — الدوري الممتاز رجال
    121,  # دوري الممتاز ب رجال
    52,   # الدوري الممتاز (ب) سيدات
    119,  # الدرجة الأولى سيدات
    51,   # الدرجة الأولى رجال
}
CUP_TOURNAMENTS = {
    131, 139, 82, 83, 84, 85, 86,  # كأس مصر (رجال/سيدات/ناشئين/ناشئات/آنسات/شباب)
    56,                            # السوبر المصري رجال
    115, 122, 123, 110,            # WBLA وكأس إفريقيا ٣×٣ والبطولات القارية
}
# matches the owner asked for a post or a news item about
MANUAL_IDS = {5325, 5337, 5874, 5947, 5965, 5966, 5967, 5968}

FINAL_STAGE = re.compile(r'النهائي|قبل النهائي|قبل نهائي|الفاصل|فاصل|ربع النهائي|النهائيات')


def important(tournament_id=None, tournament_name='', stage_name='', match_id=None):
    if match_id in MANUAL_IDS:
        return True
    if tournament_id in LEAGUE_TOURNAMENTS or tournament_id in CUP_TOURNAMENTS:
        return True
    name = tournament_name or ''
    if 'كأس' in name or 'السوبر' in name or 'إفريقيا' in name or 'WBLA' in name.upper():
        return True
    if FINAL_STAGE.search(stage_name or ''):
        return True
    return False


def sql_filter(alias='m'):
    """A SQL fragment usable in a WHERE clause, mirroring important() for the common case."""
    tids = ','.join(str(x) for x in sorted(LEAGUE_TOURNAMENTS | CUP_TOURNAMENTS))
    ids = ','.join(str(x) for x in sorted(MANUAL_IDS))
    return ("(%s.tournament_id IN (%s) OR %s.id IN (%s) OR st.name_ar LIKE '%%نهائي%%' "
            "OR st.name_ar LIKE '%%فاصل%%' OR t.name_ar LIKE '%%كأس%%' OR t.name_ar LIKE '%%السوبر%%' "
            "OR t.name_ar LIKE '%%إفريقيا%%')" % (alias, tids, alias, ids))
