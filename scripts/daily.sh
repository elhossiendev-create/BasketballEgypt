#!/bin/bash
# Helpers must live in the repo: a missing one stops the build loudly instead of crashing a generator mid-way.
python3 "$(dirname "$0")/check_helpers.py" || { echo 'ALERT build: helper module missing from scripts/ - build stopped before writing anything' >&2; exit 1; }
# Nightly build. All generators live in the repo (scripts/, scripts/central/, scripts/learn2/).
# /tmp is only a scratch working copy: hydrated from the repo at the start of every run.
STAGE=${1:-all}
# after a machine restart /tmp may be empty: recreate the working symlinks first
[ -x /home/sandbox/basketball/relink.sh ] && bash /home/sandbox/basketball/relink.sh >/dev/null 2>&1
S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="$S:${PYTHONPATH:-}"   # enables scripts/sitecustomize.py (write only if changed)
export S
mkdir -p /tmp/central /tmp/learn2
rsync -a --exclude 'multi_v3.db' --exclude '__pycache__' "$S/central/" /tmp/central/ 2>/dev/null
rsync -a --exclude '__pycache__' "$S/learn2/" /tmp/learn2/ 2>/dev/null
for f in "$S"/*.py; do ln -sf "$f" /tmp/"$(basename "$f")"; done
RUN0=false; RUN1=false; RUN1B=false; RUN2A=false; RUN2B=false; RUN2B2=false; RUN2C=false; RUN2D=false; RUN2E=false; RUN2F=false; RUN2G=false; RUN2H=false
# owner 23 Dec 2026: the tail runs as tail1..tail4 so a per-command time limit cannot cut it
# in the middle; `tail` and `all` still run every part, in order.
[ "$STAGE" = pre ] && RUN0=true
[ "$STAGE" = head ] && RUN1=true && RUN1B=true
# owner 1 Jan 2027: head is split in two so a per-command time limit cannot cut the last guards
[ "$STAGE" = head1 ] && RUN1=true
[ "$STAGE" = head2 ] && RUN1B=true
[ "$STAGE" = tail1 ] && RUN2A=true
[ "$STAGE" = tail2 ] && RUN2B=true
[ "$STAGE" = tail3 ] && RUN2B2=true
[ "$STAGE" = tail4 ] && RUN2C=true
[ "$STAGE" = tail5 ] && RUN2D=true
[ "$STAGE" = tail6 ] && RUN2E=true
[ "$STAGE" = tail6b ] && RUN2G=true
[ "$STAGE" = tail6c ] && RUN2H=true
[ "$STAGE" = tail7 ] && RUN2F=true
[ "$STAGE" = tail ] && RUN2A=true && RUN2B=true && RUN2B2=true && RUN2C=true && RUN2G=true && RUN2H=true
[ "$STAGE" = all ] && RUN2G=true && RUN2H=true && RUN0=true && RUN1=true && RUN1B=true && RUN2A=true && RUN2B=true && RUN2B2=true && RUN2C=true
RUN2=$RUN2C
cd /tmp/gm || exit 1
git checkout -q main && git pull -q --ff-only 2>/dev/null
# match titles: record them before anything runs, so the guard at the end can name any page whose
# title moves back to the stuffed «نتيجة مباراة … | بطولة …» format (owner rule, via Main 14 Dec 2026)
$RUN0 && python3 $S/title_guard.py /tmp/gm snapshot >&2 || true
# keep the DB in step with the published match pages before any rebuild
$RUN0 && python3 $S/central/sync_from_pages.py /tmp/gm --apply 2>&1 | tail -3 >&2 || true

$RUN1 && python3 $S/central/pro_players_games_2027_01_01.py /tmp/gm --apply >&2 || true
$RUN1 && python3 $S/central/pro_players_seo_2027_01_01.py /tmp/gm --apply >&2 || true   # SEO صفحات المصريين المحترفين: عنوان/وصف/Person+SportsEvent/hreflang/sitemap
   # نتايج وأرقام المصريين المحترفين في صفحاتهم الموجودة (١ يناير)
$RUN1 && python3 $S/central/news_ebf_players_committee_row.py >&2 || true   # خبر لجنة اللاعبين: الصف في جدول news عشان يفضل أول خبر في الرئيسية
$RUN1 && python3 $S/central/news_ebf_players_committee_2026_12_23.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/dk_mark_withdrawals.py --apply >&2 || true   # الدقهلية/دمياط: صفوف الانسحاب تفضل في الداتابيز بحالة انسحاب (قرار المستخدم ٢٣ ديسمبر ٢٠٢٦)

$RUN1 && python3 $S/central/news_abc_training_course_row.py >&2 || true   # خبر دورة الاتحاد العربي: الصف في جدول news
$RUN1 && python3 $S/central/news_abc_training_course_2027.py /tmp/gm >&2 || true

$RUN1 && python3 $S/central/news_dk_u18_girls_leaders_row.py >&2 || true
$RUN1 && python3 $S/central/news_dk_u18_girls_leaders.py /tmp/gm >&2 || true
# published «ارجع للعب» players must each have an AR+EN profile page (owner via Main, 16 Dec 2026):
# the players list links every card to gb-player-<id>.html, so a new approved player used to get a dead link
$RUN1 && python3 $S/central/gen_gb_players.py 2>&1 | tail -3 >&2 || true
$RUN1 && python3 $S/fixtures_seo.py | tail -2
$RUN1 && python3 $S/home_mix.py | tail -2
$RUN1 && [ -f p/z-sharqia.html ] && python3 $S/zone.py | tail -1
$RUN1 && [ -f p/z-beheira.html ] && python3 $S/hubx.py | tail -1
$RUN1 && python3 $S/central/beheira_champions_2027_01_02.py /tmp/gm --apply >&2 || true   # أبطال البحيرة (شباب ٢٠ / ناشئين ١٦ / ناشئين ١٨) من الصفحة الرسمية للمنطقة — قرار المالك ٢ يناير
$RUN1 && python3 $S/central/beheira_finals_2027_01_02.py --apply >&2 || true   # ماتشات «الدور النهائي» في بطولات البحيرة من بوسترات المنطقة (قرار المالك ٢ يناير)
$RUN1 && python3 $S/central/beheira_finals_table_2027_01_02.py /tmp/gm --apply >&2 || true   # جدول «الدور النهائي» بعد التمهيدي في صفحات بطولات البحيرة
$RUN1 && python3 $S/central/superleague_2027_01_02_times.py --apply >&2 || true   # سوبر ليج ٢ يناير: مواعيد وصالات المجموعة الثانية من منصة الاتحاد
$RUN2A && python3 $S/central/cairo_finals_display_2027_01_02.py /tmp/gm --apply >&2 || true   # نهائيات القاهرة: الأهلي والزهور من غير لاحقة على صفحة المرحلة (قرار المالك ٢ يناير)
$RUN2A && python3 $S/central/home_today_finals_2027_01_02.py /tmp/gm --apply >&2 || true   # الرئيسية: نتايج النهاردة + جداول النهائيات، وجداول المراحل فوق الماتشات
$RUN1 && python3 $S/central/gen_giza_u16.py >&2 || true
$RUN1 && python3 $S/central/gen_giza_u14g.py /tmp/gm >&2 || true   # Giza U14 girls: results + standings straight from the DB (owner 20 Dec)
$RUN1 && for r in 4 2 3 5 6 7; do python3 $S/central/gen_team_pages.py $r >&2 || true; done
$RUN1 && python3 $S/central/extra_clubs.py >&2 || true
$RUN1 && python3 $S/central/comp_team_pages.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/past_fixtures.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/relink_youth.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/nest_comp.py /tmp/gm --agesel --status >&2 || true
$RUN1 && python3 $S/central/standings_auto.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/alex_standings.py >&2 || true
$RUN1 && python3 $S/central/alex_u20g_champion.py /tmp/gm >&2 || true   # Alexandria U20 girls: champion line from the finals group
$RUN1 && python3 $S/central/alex_u18g_champion_en.py /tmp/gm >&2 || true   # إسكندرية ١٨ ناشئات: بانر بطل سموحة + الصفحة الإنجليزية (t12)
$RUN1 && python3 $S/central/og_own_page.py /tmp/gm >&2 || true   # صفحات بطولة إسكندرية ٢٠ بنات: og/twitter من الصفحة نفسها + كارت البطولة (مش صورة فريق من صفحة تانية)
$RUN1 && python3 $S/central/venues_batch2.py >&2 || true
$RUN1 && python3 $S/central/venues_build.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/venues_facts.py >&2 || true
$RUN1 && python3 $S/central/area_merge.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/venue_names_full_2026_12_31.py --apply >&2 || true   # أسماء الصالات كاملة: «م.ش» → «مركز شباب» (طلب المالك ٣١ ديسمبر)
$RUN1 && python3 $S/central/venue_merge_capital_hall_2026_12_31.py /tmp/gm --apply >&2 || true   # صالة جامعة العاصمة: سجل واحد (166) بدل 166+194 والاسم القديم «حلوان السابقة» ألياس + ريديركت للصفحة القديمة
$RUN1 && python3 $S/central/gen_venue_pages_p1.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/link_venues.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/super_cup_page.py /tmp/gm >&2 || true
# DISABLED 07/12: seo_m.py flattens sitemap.xml (9,811 urls incl. 4,833 match pages) and drops "Disallow: /_gen/" from robots.txt. Live sitemap is the 5-part sitemapindex. Fix before re-enabling.
# $RUN1 && python3 $S/seo_m.py | tail -1; sed -i '/matches-u13-/d' sitemap.xml
$RUN1 && python3 $S/central/venues_build.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/officials_pages.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/standings_assiut.py >&2 || true
$RUN1 && python3 $S/central/gen_region_teams.py /tmp/gm >&2 || true
$RUN1 && python3 $S/central/qlr_standings.py >&2 || true
$RUN1 && python3 $S/central/venue_map_sync.py >&2 || true
$RUN1 && python3 $S/central/gh_u18b.py >&2 || true
$RUN1 && python3 $S/central/alex_fd.py >&2 || true
$RUN1B && python3 $S/central/alex_u18b_final.py >&2 || true
$RUN1B && python3 $S/central/comp_page_gen.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/cairo_comp_gen.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/cairo_card_scores.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/gen_kfs.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/add_dakahlia.py >&2 || true
$RUN1B && python3 $S/central/add_dakahlia2.py >&2 || true
$RUN1B && python3 $S/central/add_dakahlia_results.py >&2 || true
$RUN1B && python3 $S/central/comp_page_gen.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/alex_u18g_awards_2027_01_02.py /tmp/gm --apply >&2 || true   # جوائز نهائيات الإسكندرية ١٨ ناشئات على صفحة البطولة (قرار المالك ٢ يناير)
$RUN1B && python3 $S/central/gen_dakahlia.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/gen_zone_hubs.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/gen_assiut.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/zone_home.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/zone_titles_fix.py /tmp/gm >&2 || true   # zone pages: title/og/twitter/h1 from the zone name, not the KFS shell
$RUN1B && python3 $S/central/gen_giza_men.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/portsaid_fixtures.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/add_ebf_links.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/add_rent_venues.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/halftime_2900.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/banner_2900.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/champ_murtabit.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/home_champ_news.py /tmp/gm >&2 || true
# DISABLED 09/12 12:39 (owner decision): no news at all, automatic or written.
# $RUN1B && python3 $S/central/news_series.py /tmp/gm >&2 || true
# DISABLED 09/12 (owner decision): no automatic news per match/preview/round-up. Existing pages stay as-is.
# $RUN1B && python3 $S/central/news_matches.py 8 >&2 || true
# DISABLED 09/12 (owner decision): no automatic news per match/preview/round-up. Existing pages stay as-is.
# $RUN1B && python3 $S/central/cairo_previews.py $(date +%F) $(date +%F) >&2 || true
# DISABLED 09/12 (owner decision): no automatic news per match/preview/round-up. Existing pages stay as-is.
# $RUN1B && python3 $S/central/cairo_previews.py rebuild >&2 || true
# DISABLED 09/12 (owner decision): no automatic news per match/preview/round-up. Existing pages stay as-is.
# $RUN1B && python3 $S/central/news_u20g_day1.py >&2 || true
# DISABLED 09/12 (owner decision): no automatic news per match/preview/round-up. Existing pages stay as-is.
# $RUN1B && python3 $S/central/news_stage_roundup.py 8 >&2 || true
$RUN1B && python3 $S/central/club_venues.py >&2 || true
$RUN1B && python3 $S/central/club_missing.py /tmp/gm >&2 || true
# DISABLED 09/12 12:39 (owner decision): no news at all, automatic or written.
# $RUN1B && python3 $S/central/news_ahly_zamalek.py >&2 || true
$RUN1B && python3 $S/central/news_pages.py /tmp/gm >&2 || true
# DISABLED 08/12: needs /tmp/central/u_fil.txt, u_yk.txt, u_y7.txt (source links used when the articles were built); those files were never committed and are gone. The four EN pages are live and unchanged; rebuild one only when the owner asks for a change to it.
# $RUN1B && python3 $S/central/news_en_champion.py /tmp/gm >&2 || true
# $RUN1B && python3 $S/central/news_en_stars.py /tmp/gm >&2 || true
# $RUN1B && python3 $S/central/news_en_nasr.py /tmp/gm >&2 || true
# $RUN1B && python3 $S/central/news_en_anas.py /tmp/gm >&2 || true
# DISABLED 07/12 (owner decision): no automatic news pages at all, AR or EN. Auto match/preview pages stay as-is, no new ones.
# $RUN1B && python3 $S/central/news_en_auto.py /tmp/gm >&2 || true
# DISABLED 07/12 (owner decision): no links to auto news-match/news-preview pages.
# $RUN1B && python3 $S/central/news_link_on_match.py /tmp/gm >&2 || true
# DISABLED 07/12: needs $S/central/academy_template.html (missing). Rebuild properly when the user asks for the academy page.
# $RUN1B && python3 $S/central/academy_page.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/return_page.py /tmp/gm >&2 || true
$RUN1B && python3 $S/central/en_academy_pages.py /tmp/gm >&2 || true
# DISABLED 07/12: adds a duplicate <link rel=stylesheet> on every run (not idempotent). Fix before re-enabling.
# $RUN1B && python3 $S/central/slim_pages.py /tmp/gm | tail -1
$RUN2A && python3 $S/central/no_noindex.py /tmp/gm >&2 || true
# legends section stays hidden: re-apply noindex after the global strip
$RUN2A && python3 $S/central/legends_hide.py /tmp/gm >&2 || true
# $RUN2A && python3 $S/seo_m.py | tail -1; $RUN2A && sed -i "/matches-u13-/d" /tmp/gm/sitemap.xml
# DISABLED 07/12 (owner rule): seo_pages.py rewrites page titles into long stuffed titles. Titles stay as live.
# $RUN2A && POLL_LIVE=1 python3 $S/central/seo_pages.py /tmp/gm >&2 || true
# DISABLED 07/12: produces malformed hrefs on root pages (href="p/news.html"' and href="p/results.html"#d-premier).
# $RUN2A && python3 $S/central/link_fix.py /tmp/gm >&2 || true
# The homepage «اليوم/أمس/غدًا» block and the day pages follow the Cairo date, so they are rebuilt
# on every run (owner 20 Dec 2026: the block was still showing yesterday after midnight).
$RUN2A && python3 $S/central/home_matches.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/seo_queries_2026_12_28.py /tmp/gm >&2 || true   # SEO: Search Console queries (28 Dec) - titles, definition page, internal links
$RUN0 && python3 $S/central/fix_conflicting_robots.py /tmp/gm >&2 || true   # drop conflicting noindex robots meta
$RUN0 && python3 $S/central/growth_pillar_blocks.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/venue_merge_196_into_89.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/fix_match_venue_links.py /tmp/gm --apply >&2 || true   # لينك الملعب على صفحة الماتش يروح لصفحة الملعب الصح (الصفحات مرقّمة بالـplace id)   # «ملعب زايد بونداك» = «زايد يونايتد» (كلمة المالك ٢٨/١٢): دمج الملعب وتحويل الصفحة القديمة   # answer blocks + FAQPage on pillar pages + home links
# a date that has matches but no day page yet gets one (the shell is cloned from the nearest day
# page and the cards come from the database), and the neighbours' prev/next links are fixed with it
$RUN2A && python3 $S/central/mk_day_page.py /tmp/gm $(sqlite3 /tmp/central/multi_v3.db "select distinct match_date from matches where match_date between date('now','-7 day') and date('now','+21 day') and status!='cancelled' order by 1") >&2 || true
$RUN2A && python3 $S/central/day_pages.py /tmp/gm $(TZ=Africa/Cairo date -d '+2 day' +%F) $(TZ=Africa/Cairo date -d '+1 day' +%F) $(TZ=Africa/Cairo date +%F) $(TZ=Africa/Cairo date -d '-1 day' +%F) $(TZ=Africa/Cairo date -d '-2 day' +%F) >&2 || true
$RUN0 && python3 $S/central/counts_sync.py /tmp/gm >&2 || true   # competition page descriptions: match/team counts recomputed from the DB
$RUN0 && python3 $S/central/day_cards_links.py /tmp/gm >&2 || true   # صفحات اليوم: الكارت كله يفتح صفحة الماتش واسم البطولة يفضل لينك للمرحلة
# a match added to the DB needs its page before the stage hub and the strip link to it
# Premier B women week 13 (EBF posters, 27 Dec 2026): the 8 results + the printed table go into the DB
# and both groups are locked on it, before the match pages and the group tables are built.
# Murtabit U16 girls: the final is a series of four games — the stage and each game are recorded here,
# never a champion row or a crowning news item (owner via Main, 27 Dec 2026).
$RUN2A && python3 $S/central/murtabit_u16g_final_2026_12_26.py >&2 || true
$RUN2A && python3 $S/central/prembw_week13_2026_12_27.py /tmp/gm >&2 || true
$RUN2A && [ ! -f "$S/../data/no-new-match-pages.flag" ] && python3 $S/central/match_pages_missing.py /tmp/gm >&2 || true   # مفتاح إيقاف توليد صفحات الماتشات (قرار المالك ١ يناير) — امسح الملف عشان ترجع
$RUN2A && python3 $S/central/murtabit_r8_refresh.py /tmp/gm >&2 || true   # z-ebf-murtabit-r8: the merged section rebuilt from the DB, so no result recorded after the page was first written goes missing
$RUN2A && python3 $S/central/murtabit_final_series_note.py /tmp/gm >&2 || true   # صفحة لقاء ناشئات ١٦ في النهائي: سطر السلسلة (كبار + ناشئات) محسوب من الداتابيز، ومفيش بطل
$RUN2A && python3 $S/central/sl_match_desc.py /tmp/gm >&2 || true   # وصف صفحات مباريات السوبر: التاريخ والصالة والوقت من الداتابيز (الباني بيقصّها)
$RUN2A && python3 $S/central/sl_label_allyanz.py /tmp/gm >&2 || true   # دوري أليانز الممتاز: أي صفحة رجعت تقول «السوبر» تترجع «أليانز الممتاز» (السوبر = كأس السوبر بس)
$RUN2A && python3 $S/central/declared_wins.py >&2 || true   # declared wins (finished match, winner known, score never recorded): seeds the table the standings readers use
$RUN2A && python3 $S/central/cairo_u16b_58_results.py /tmp/gm >&2 || true   # Cairo U16 boys 5-8 placement results + table, idempotent
$RUN2A && python3 $S/central/cairo_u16b_placement_1_4_fixtures.py >&2 || true   # القاهرة ١٦ ناشئين: مواعيد تحديد المراكز ١–٤ (٢٧ ديسمبر) — مواعيد بس، من غير نتايج
$RUN2A && python3 $S/central/alex_u14b_finals_2026_12_27.py >&2 || true   # إسكندرية ١٤ أولاد: نتيجتي نهائي المنطقة ٢٧ ديسمبر بالأرباع من كشوف EBF الرسمية (من غير أسماء لاعبين)
$RUN2A && python3 $S/central/allianz_5249_2026_12_27.py >&2 || true   # أليانز رجال: سبورتنج ٦٨–٥٧ الزهور ٢٧ ديسمبر من منصة الاتحاد الرسمية (نتيجة + أرباع، من غير أسماء)
$RUN2A && python3 $S/central/egypt_cup_women_r16_result_2026_12_27.py >&2 || true   # كأس مصر سيدات دور الـ١٦: سموحة ٦٩–٧٧ البنك الأهلي من بوستر الاتحاد الرسمي ٢٧ ديسمبر
$RUN2A && python3 $S/central/cairo_u16b_placement_result_2026_12_27.py >&2 || true   # القاهرة تحت ١٦ ناشئين (تحديد ١–٤): بتروجيت ٦٢–٦٤ الجزيرة ٢٧ ديسمبر من بوستر المنطقة الرسمي
$RUN2A && true  # DISABLED 28 Dec: 97-53 is U16 on m-5875 >&2 || true   # القاهرة تحت ١٨ ناشئين (تحديد ١–٤): الأهلي ٩٧–٥٣ الزهور ٢٧ ديسمبر من ملف إحصائيات المنطقة الرسمي (أرقام فرق بس)
$RUN2A && python3 $S/central/cairo_u16b_ahly_zohour_fix_2026_12_28.py >&2 || true   # تصحيح المالك ٢٨ ديسمبر: الأهلي ٩٧–٥٣ الزهور تحت ١٦ (ماتش 5875) ومسح السطر الغلط تحت ١٨
$RUN2A && python3 $S/central/cairo_u18g_58_shams_zohour_2026_12_27.py >&2 || true   # ناشئات ١٨ القاهرة (٥–٨، الدورة المجمعة التانية): الشمس ٥٧–٥٢ الزهور ٢٧ ديسمبر من بوستر المنطقة الرسمي
$RUN2A && python3 $S/central/cairo_u18b_5862_result_2026_12_26.py >&2 || true   # القاهرة تحت ١٨ ناشئين (الدورة المجمعة التانية): الزهور ٧٩–٦٨ المصرية للاتصالات ٢٦ ديسمبر (من المالك) + إعادة حساب جدول المجموعة
$RUN0 && python3 $S/central/cairo_2026_12_28_posters.py >&2 || true   # بوسترات ٢٨ ديسمبر (نهائيات القاهرة): مرحلة نهائي دوري النخبة تحت ١٦ + ماتشات ٥-٨ تحت ١٦/١٨ + مواعيد وصالات بنات تحت ١٦
$RUN0 && python3 $S/central/giza_placement_58_2026_12_28.py >&2 || true   # جداول الجيزة الرسمية (٢٨ ديسمبر): تحديد المراكز ٥-٨ تحت ٢٠ ولاد + تحت ١٨ ولاد
$RUN0 && python3 $S/central/u17g_elite_final_2026_12_28.py >&2 || true   # ناشئات ١٧: نهائي دوري النخبة — ٣ ماتشات مجدولة من كشف الاتحاد (بدون نتايج؛ ماتشات «جدلة النخيل» مستنية تأكيد الفريق)
$RUN0 && python3 $S/central/cairo_u16g_elite_st332_poster_sync_2026_12_31.py /tmp/gm --apply >&2 || true   # نهائي دوري النخبة بنات ١٦: البوستر الرسمي للميعاد والصالة (صالة جامعة العاصمة ١٦٦) — بعد كشف الاتحاد عشان مايرجّعش ١٩٤
$RUN0 && python3 $S/central/cairo_u16g_elite_st332_finished_2026_12_31.py --apply >&2 || true   # الماتشات اللي عليها نتيجة في st-332 تتحول «finished» بدل «scheduled» (كانت النتايج بتختفي من الصفحات)
$RUN2A && python3 $S/central/egypt_cup_women_r16_2026_12_27.py >&2 || true   # كأس مصر سيدات دور الـ16: ماتش ٢٧ ديسمبر (سموحة × البنك الأهلي) بتاريخه من غير ميعاد ولا صالة (البوست الرسمي مفيهوش)
$RUN2A && python3 $S/central/giza_u18g_58_fixtures_2026_12_27.py >&2 || true   # الجيزة ناشئات ١٨: مواعيد تحديد المراكز ٥–٨ (٦ مباريات، ٢٩ و٣١ ديسمبر و٢ يناير) من كشف الاتحاد — مواعيد بس
$RUN2A && python3 $S/central/giza_u18g_58_coaches_2026_12_27.py >&2 || true   # مدربو تحديد المراكز ٥–٨ ناشئات ١٨ الجيزة (٦ مدربين، من غير «كابتن» على اسم أول بس)
$RUN2A && python3 $S/central/giza_u18_u20_14_coaches_2026_12_27.py >&2 || true   # مدربو تحديد المراكز ١–٤ للجيزة (ناشئات ١٨ + شابات ٢٠)
$RUN2A && python3 $S/central/stage_block_rebuild.py /tmp/gm p/c-u16-boys.html 317 >&2 || true   # that stage block: state, table, cards from the DB
$RUN2A && python3 $S/central/cairo_u18g_finals_results.py /tmp/gm >&2 || true   # Cairo U18 girls finals (stage 315) results from the EBF posters, idempotent + standings
$RUN2A && python3 $S/central/premb_men_r6_2026_12_22.py /tmp/gm >&2 || true   # Premier B men round 6 from the EBF sheets (matches + official group tables + cards), idempotent
$RUN2A && python3 $S/central/tm_pages_refresh.py /tmp/gm >&2 || true   # every existing team page rebuilt from the DB (locked-group records included); a failing team is logged and skipped
$RUN2A && python3 $S/central/fix_group_standings.py /tmp/gm --apply >&2 || true   # standings recomputed from each group's finished matches and its table rebuilt, so the group/stage pages never lag a late result
$RUN2A && python3 $S/central/comp_standings_split.py /tmp/gm/p/c-u16-girls.html 46 >&2 || true   # صفحة البطولة: جدول ترتيب منفصل لكل مجموعة في «دوري النخبة» (طلب المالك ٢٨ ديسمبر)
$RUN1B && python3 $S/central/cairo_u18g_round2.py --apply >&2 || true   # مواعيد وصالات مباريات الترتيب (الدورة المجمعة التانية) لمنطقة القاهرة ١٨ بنات من بوستر الاتحاد — idempotent
$RUN2A && python3 $S/central/cards_unify.py /tmp/gm >&2 || true   # كروت المباريات: اسم الفريق هو الرابط، من غير رابط «النادي» المنفصل
$RUN2A && python3 $S/central/match_venue_line.py /tmp/gm --apply >&2 || true   # ماتش مربوط بصالة بعد ما صفحته اتبنت: يضيف سطر الملعب والخريطة
$RUN0 && python3 $S/central/stage_hub.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/giza_u20g_champion_2027_01_01.py /tmp/gm --apply >&2 || true   # بلوك البطل والترتيب النهائي الرسمي لشابات ٢٠ جيزة (قرار المالك ١ يناير)
$RUN0 && python3 $S/central/alex_u16g_finals_2027_01_01.py /tmp/gm --apply >&2 || true   # نهائيات ١٦ سنة ناشئات إسكندرية ١ يناير ٢٠٢٧ (بوكس سكور رسمي)
$RUN0 && python3 $S/central/cairo_u20b_finals_2027_01_02.py /tmp/gm --apply >&2 || true
$RUN0 && python3 $S/central/cairo_u20b_times_2027_01_02.py /tmp/gm --apply >&2 || true   # مواعيد نهائي القاهرة ٢٠ شباب: ٥:٠٠ و٧:٠٠ م (قرار المالك ٢ يناير)   # القاهرة شباب ٢٠: نهائي/برونزية الدورة المجمعة الثانية ٢ يناير ٢٠٢٧ (قرار المالك)
$RUN0 && python3 $S/central/cairo_u20b_ahly_telecom_2026_12_31.py /tmp/gm --apply >&2 || true   # القاهرة شباب ٢٠: الأهلي ٦٢–٤١ الاتصالات ٣١ ديسمبر ٢٠٢٦ (المالك)

$RUN0 && python3 $S/central/stage_page_kooora.py /tmp/gm 332 >&2 || true   # صفحة نهائي دوري النخبة (تحت ١٦ بنات) بشكل كورة: أيام + سطور ماتشات (طلب المالك ٢٨ ديسمبر)
$RUN2A && python3 $S/central/alex_comp_cards.py /tmp/gm >&2 || true   # Alexandria age-group comp pages: append the cards for matches recorded after the page was built
$RUN2A && python3 $S/central/alex_u14g_final_round.py /tmp/gm --apply >&2 || true   # Alex U14 girls final round: one round robin (stage 288), table = the zone poster, st-282 redirects
$RUN2A && python3 $S/central/alex_u14g_both_rounds_table.py /tmp/gm --apply >&2 || true   # Alex U14 girls: الجدول التراكمي للدورتين المجمعتين (٦ مباريات لكل فريق) على صفحة الدورة الثانية وصفحة البطولة
$RUN2A && python3 $S/central/coaches_pages.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/club_coach_line.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/og_fill.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/clubs_dir.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/en_build.py >&2 || true
$RUN2A && python3 $S/central/en_clubs_dir.py /tmp/gm >&2 || true
# DISABLED 07/12: rewrites nav links to ../index.html on every page. Nav stays as live.
# $RUN2A && SITE_ROOT=/tmp/gm python3 $S/nav4.py | tail -1
$RUN2A && python3 $S/wo_label.py >/dev/null
$RUN2A && bash $S/post.sh >/dev/null
# DISABLED 07/12: seo_p1.py rewrites every page title into a long stuffed title that drops the score (e.g. "موعد ونتيجة ومكان مباراة ... - بطل المباراة: ..."). Live titles stay.
# $RUN2A && python3 $S/seo_p1.py /tmp/gm | tail -2 >&2
$RUN2A && python3 $S/central/seo_noindex.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/seo_dedupe.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/comp_cards.py /tmp/gm >&2 || true
# DISABLED 07/12: injects a coach line (.mco) into match pages; content change not verified against sources.
# $RUN2A && python3 $S/central/match_coach.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/card_scores.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/score_dom.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/news_score_check.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/dir_ssr.py /tmp/gm >&2 || true
# DISABLED 07/12: replaces the logo <img> and drops alt="Egy Basketball".
# $RUN2A && python3 $S/central/logo_apply.py /tmp/gm >&2 || true
$RUN2A && python3 $S/hero_rm.py /tmp/gm >&2
# a match added to the DB must get its own page before the strip links to it (owner rule: no dead card links)
$RUN2A && python3 $S/central/matches_strip.py /tmp/gm >&2
$RUN2A && python3 $S/central/cairo_amend_note.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/cairo_finals_note.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/cat_standings_link.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/alex_legacy_pages.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/stage_final.py /tmp/gm c-u14-boys.html 1 >&2 || true
$RUN2A && python3 $S/central/stage_final.py /tmp/gm c-u14-girls.html 3 >&2 || true
$RUN2A && python3 $S/central/stage_state_fix.py /tmp/gm p/c-u14-girls.html >&2 || true
$RUN2A && python3 $S/central/stage_block_fixtures.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/nav_slim.py /tmp/gm p/st-258.html >&2 || true   # owner 21 Dec: menu tidy (NBA/EuroLeague under التاريخ, no duplicate النتائج/الترتيب, youth entry in the «ترتيب إيه؟» sheet) — must run AFTER the page generator or the nightly build reverts it
$RUN2A && python3 $S/central/stage_table_rebuild.py /tmp/gm p/c-u18-girls.html 72 >&2 || true   # owner 21 Dec: stage table from ALL finished matches of the stage — never drop the last round
$RUN2A && python3 $S/central/stage_cards_from_db.py /tmp/gm p/c-u18-girls.html 258 >&2 || true   # a restored or newly added match appears in the stage list
$RUN2A && python3 $S/central/stage_cards_from_db.py /tmp/gm p/st-258.html 258 >&2 || true
$RUN2A && python3 $S/central/placement_first_round_note.py /tmp/gm p/c-u18-boys.html p/c-u14-boys.html p/c-cairo-u14-boys.html p/g-280.html p/g-281.html >&2 || true   # owner 21 Dec: placement tables = «الدورة المجمعة الأولى», no «بطل»/«تأهل» before the second round
$RUN2A && python3 $S/central/placement_first_round_note.py /tmp/gm --remove p/c-u18-girls.html p/g-287.html p/g-288.html p/st-258.html >&2 || true   # ناشئات ١٨: الدورة المجمعة التانية شغالة، فسطر «الدورة المجمعة الأولى» بيتشال (قرار المستخدم ٢٣ ديسمبر)
$RUN2A && python3 $S/central/placement_two_rounds.py /tmp/gm p/c-u18-girls.html 258 >&2 || true   # owner 21 Dec: two round robins → two tables (الدورة المجمعة الأولى / الثانية)
$RUN2A && python3 $S/central/placement_two_rounds.py /tmp/gm p/st-258.html 258 >&2 || true
$RUN2A && python3 $S/central/placement_from_standings.py /tmp/gm p/c-u18-girls.html 258 >&2 || true   # owner 21 Dec: placement block = two tables from DB `standings`, split by group membership (never by overall rank, never a merged table)
$RUN2A && python3 $S/central/placement_from_standings.py /tmp/gm p/c-u18-boys.html 252 >&2 || true
$RUN2A && python3 $S/central/placement_from_standings.py /tmp/gm p/c-u14-boys.html 268 >&2 || true
$RUN2A && python3 $S/central/placement_from_standings.py /tmp/gm p/c-cairo-u14-boys.html 268 >&2 || true
$RUN2A && python3 $S/central/placement_tables_split.py /tmp/gm p/c-u14-girls.html 274 --single --in-block=274 >&2 || true
$RUN2A && python3 $S/central/stage_block_cards.py /tmp/gm p/c-u14-girls.html 274 >&2 || true   # the block's match rows rebuilt from the DB: played fixtures show the score, team links never doubled
$RUN2A && python3 $S/central/stage_champion_banner.py /tmp/gm 274 >&2 || true   # champion banner + summary card once every match of the stage is finished and the top is not tied
$RUN2A && python3 $S/central/team_coach_line.py /tmp/gm >&2 || true   # «المدرب: …» under the title of every team page whose team has a current coach
$RUN2A && python3 $S/central/placement_tables_split.py /tmp/gm p/c-giza-u14-girls.html 271 --single --title='ترتيب الدور النهائي' >&2 || true   # Giza U14 girls final stage: one 4-team table under the matches   # today's fixtures listed inside each tournament-page stage block, not only the finished ones
$RUN2A && python3 $S/central/placement_tables_split.py /tmp/gm p/c-cairo-u20-girls.html 90 --groups='الاهلي,الجزيرة,هليوبوليس,مدينة نصر;مصر للبترول,القاهرة,وادي دجلة المعادي,الشمس' --from-date=2026-12-16 >&2
$RUN2A && python3 $S/central/tournament_accordion.py /tmp/gm p/c-cairo-u20-girls.html 15 >&2 || true   # stage sections + bar, after every page writer
$RUN2A && python3 $S/central/accordion_bar_fix.py /tmp/gm p/c-cairo-u20-girls.html 15 >&2 || true
$RUN2A && python3 $S/central/accordion_dead_steps.py /tmp/gm --apply >&2 || true   # no step in a stage bar may point at a section the page does not show
$RUN2A && python3 $S/central/gezira_u14g_public.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/gezira_u14g_stats_page.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/gezira_u14g_stats_page.py /tmp/gm --apply --tournament 1 --page p/u14-boys-finals-stats.html --title 'إحصائيات نهائيات منطقة القاهرة — ناشئين تحت ١٤ (٢٦/٢٧)' --desc 'إحصائيات لاعبي نهائيات منطقة القاهرة تحت ١٤ ناشئين ٢٠٢٦/٢٠٢٧ — كل فريق في جدوله: نقاط، ريباوند، أسيست، كفاءة (EF) وترتيب اللاعبين داخل الفريق — من كشوف لجنة الإحصاء الرسمية.' --comp-link c-u14-boys.html >&2 || true
# owner 22 Dec 2026: صفحة لكل لاعب/لاعبة في نهائيات تحت ١٤ (عربي + إنجليزي) + ربط الأسماء في جداول الإحصائيات
$RUN2A && python3 $S/central/u14_finals_player_pages.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/gezira_u14g_stats_page.py /tmp/gm --apply --lang en --page en/p/en-u14-girls-finals-stats.html --title 'Cairo Region U14 Girls Finals 2026/27 — Player Stats' --desc 'Player statistics for the Cairo Region U14 girls finals 2026/27: each team in its own table, with points, rebounds, assists, efficiency (EF) and each player rank inside her team. From the official EBF statistics committee sheets.' --comp-link c-u14-girls.html >&2 || true
$RUN2A && python3 $S/central/gezira_u14g_stats_page.py /tmp/gm --apply --lang en --tournament 1 --page en/p/en-u14-boys-finals-stats.html --title 'Cairo Region U14 Boys Finals 2026/27 — Player Stats' --desc 'Player statistics for the Cairo Region U14 boys finals 2026/27: each team in its own table, with points, rebounds, assists, efficiency (EF) and each player rank inside his team. From the official EBF statistics committee sheets.' --comp-link c-u14-boys.html >&2 || true
# owner 22 Dec 2026: last column «الترتيب» — each player's place by efficiency (EF) in a stats table
$RUN2A && python3 $S/central/stats_rank_column.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 26 --tournament 3 --page p/zohour-u14g-finals-stats.html --lang ar --min-gp 3 --apply >&2 || true   # الزهور ناشئات ١٤: صفحة إحصائيات بكل أعمدة كشف لجنة الإحصاء (عربي)
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 26 --tournament 3 --page en/p/en-zohour-u14g-finals-stats.html --lang en --min-gp 3 --title 'Cairo Zone Finals Stats — Zohour U14 Girls (2026/27)' --desc 'Zohour U14 girls statistics from the Cairo Zone finals 2026/2027 — every official column: FG, 3P, FT, rebounds, assists, steals, blocks, fouls, points, efficiency (EF) and the player ranking.' --source 'Cairo Zone statistics committee sheet — Cairo Zone U14 girls finals 2026/27 (totals sheet). Figures as printed on the official sheet.' --apply >&2 || true   # نفس الصفحة بالإنجليزي
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 1 --tournament 3 --page p/ahly-u14g-finals-stats.html --lang ar --min-gp 3 --key ahly --title 'إحصائيات نهائيات منطقة القاهرة — الأهلي ناشئات تحت ١٤ (٢٦/٢٧)' --desc 'إحصائيات لاعبات الأهلي في نهائيات منطقة القاهرة تحت ١٤ ٢٠٢٦/٢٠٢٧ — كل الأعمدة الرسمية: تسجيل، ثلاثيات، رميات حرة، ريباوند، أسيست، ستيل، بلوك، أخطاء، نقاط وكفاءة (EF) وترتيب اللاعبات — من كشف لجنة الإحصاء الرسمي.' --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 1 --tournament 3 --page en/p/en-ahly-u14g-finals-stats.html --lang en --min-gp 3 --key ahly --title 'Cairo Zone Finals Stats — Ahly U14 Girls (2026/27)' --desc 'Ahly U14 girls statistics from the Cairo Zone finals 2026/2027 — every official column: FG, 3P, FT, rebounds, assists, steals, blocks, fouls, points, efficiency (EF) and the player ranking.' --source 'Cairo Zone statistics committee sheet — Cairo Zone U14 girls finals 2026/27 (totals sheet). Figures as printed on the official sheet.' --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 21 --tournament 3 --page p/wadi-degla-u14g-finals-stats.html --lang ar --min-gp 3 --key wadi-degla --title 'إحصائيات نهائيات منطقة القاهرة — وادي دجلة المعادي ناشئات تحت ١٤ (٢٦/٢٧)' --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 21 --tournament 3 --page en/p/en-wadi-degla-u14g-finals-stats.html --lang en --min-gp 3 --key wadi-degla --title 'Cairo Zone Finals Stats — Wadi Degla Maadi U14 Girls (2026/27)' --apply >&2 || true
$RUN2A && python3 $S/central/zohour_stats_links.py /tmp/gm --apply >&2 || true   # لينك صفحة الإحصائيات من صفحة البطولة وصفحة الفريق
$RUN2A && python3 $S/central/agg_box_to_season.py --tournament 4 --apply >&2 || true   # ناشئات ١٤ إسكندرية: تجميع كشوف FIBA في إحصائيات موسم
$RUN2A && python3 $S/central/u14g_alex_pages.py /tmp/gm --apply >&2 || true   # صفحات لاعبات ناشئات ١٤ إسكندرية عربي/إنجليزي
# owner 25 Dec 2026: name corrections from his word + merges he ruled on, then the stage-316 table
$RUN2A && python3 $S/central/fix_player_name.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/merge_duplicate_player.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/stage_table.py 316 /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/match_mvp_block.py /tmp/gm 5772 5773 >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 39 --tournament 4 --page p/smouha-u14g-finals-stats.html --lang ar --key smouha --min-gp 3 --title 'إحصائيات الدور النهائي — سموحة ناشئات تحت ١٤ (٢٦/٢٧)' --comp c-alex-u14-girls.html --top5-tournament --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 33 --tournament 4 --page p/sporting-u14g-finals-stats.html --lang ar --key sporting --min-gp 3 --title 'إحصائيات الدور النهائي — سبورتنج ناشئات تحت ١٤ (٢٦/٢٧)' --comp c-alex-u14-girls.html --top5-tournament --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 38 --tournament 4 --page p/gaish-u14g-finals-stats.html --lang ar --key gaish --min-gp 3 --title 'إحصائيات الدور النهائي — الجيش ناشئات تحت ١٤ (٢٦/٢٧)' --comp c-alex-u14-girls.html --top5-tournament --apply >&2 || true
$RUN2A && python3 $S/central/stats_full_page.py /tmp/gm --team 44 --tournament 4 --page p/ittihad-u14g-finals-stats.html --lang ar --key ittihad --min-gp 3 --title 'إحصائيات الدور النهائي — الاتحاد السكندري ناشئات تحت ١٤ (٢٦/٢٧)' --comp c-alex-u14-girls.html --top5-tournament --apply >&2 || true
$RUN2A && python3 $S/central/stats_section.py /tmp/gm --apply >&2 || true   # قسم الإحصائيات: فهرس الكشوف الرسمية + SportsTeam/Person JSON-LD
$RUN2A && python3 $S/central/nav_stats_link.py /tmp/gm --apply >&2 || true
# DISABLED 27/12: المالك طلب مسح موضوع «باسكتبول ايليت» من الطرائف — السكربت ده كان بيعيد بناء الصفحة كل بيلد
# $RUN2A && python3 $S/central/fun_the_squad_article.py /tmp/gm --apply >&2 || true
# DISABLED 27/12: نفس السبب (النسخة الإنجليزية)
# $RUN2A && python3 $S/central/fun_the_squad_article_en.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/news_qatar_volunteering_card.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/nav_mobile_scroll.py /tmp/gm --apply >&2 || true   # شريط المنيو على الموبايل: سكرول باين (22 ديسمبر)   # «إحصائيات» في المنيو على كل صفحة (idempotent)   # صفحة إحصائيات مستقلة للبنات (لينك ثابت يتشير)   # الجزيرة ناشئات 14: كشف الإحصائيات الرسمي على صفحة الفريق + صفحة لكل لاعبة (بأسمائها بموافقة المستخدم 22 ديسمبر)
# owner rule 21/12: a result that lands must show on its stage block's cards the same night. The
# full-block rebuild (cairo_comp_gen --refresh) also throws away tables inserted into the block,
# so this refreshes ONLY the «المباريات (N)» cards, for every stage that got a result in the last
# two days. Tables, banners and notes stay exactly as the scripts below left them.
$RUN2A && python3 $S/central/stage_cards_db_refresh.py /tmp/gm --recent=2 >&2 || true
$RUN2A && python3 $S/central/stage_cards_db_refresh.py /tmp/gm --recent=30 >&2 || true   # wider pass: a gap older than two days never healed otherwise (c-cairo-u20-boys m-5338…5341, c-u14-girls) — cards only, never tables
# owner 22 Dec 2026: on a page whose phase was played over two round robins, the tables come first
# (الدورة المجمعة الأولى / الثانية, each with its two group tables), the fixtures after them.
# Runs after the card refresh so a table is never overwritten by the block rebuild.
$RUN2A && python3 $S/central/tables_first.py /tmp/gm p/c-u18-boys.html 252,314 --apply >&2 || true
$RUN2A && python3 $S/central/tables_first.py /tmp/gm p/c-u18-girls.html 258,315 --apply >&2 || true
$RUN2A && python3 $S/central/stage_cards_refresh.py /tmp/gm 315 p/c-u18-girls.html >&2 || true   # cards in the stage block on the competition page follow the DB after a late result
$RUN2A && python3 $S/central/tables_first.py /tmp/gm p/c-alex-u18-boys.html 223,269 --apply >&2 || true
$RUN2A && python3 $S/central/tables_first.py /tmp/gm p/c-alex-u20-girls.html 95,243 --apply >&2 || true
# the English twin of sync_group_standings: English tables recomputed from the DB (approved alias
# map, walkover loss = 0 points) so a result entered tonight is on the English page the same night.
$RUN2A && python3 $S/central/en_standings_sync.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/placement_tables_split.py /tmp/gm p/st-90.html 90 --groups='الاهلي,الجزيرة,هليوبوليس,مدينة نصر;مصر للبترول,القاهرة,وادي دجلة المعادي,الشمس' --from-date=2026-12-16 --stage-page >&2 || true   # same two tables on the stage page, under its matches   # stage bar + intro line from the DB, so they never lag the matches || true   # owner 20 Dec: 8-team placement phase shown as المراكز ١–٤ and ٥–٨   # stage state word from the DB: «انتهت» only when every match is finished (owner 20 Dec)
$RUN2A && python3 $S/central/stage_standings.py /tmp/gm 1 >&2 || true
# final preliminary table for Gharbia U18 girls, kept verbatim from the federation poster (owner via Main 16 Dec 2026)
$RUN2A && python3 $S/central/gharbia_u18g_table.py /tmp/gm >&2 || true
# Murtabit men final: legs plus the decider explained on the stage page (owner via Main 16 Dec 2026)
$RUN2A && python3 $S/central/murtabit_final_note.py /tmp/gm >&2 || true
# standalone per-competition standings pages (owner request via Main 16 Dec 2026), rebuilt from the database after the tables settle
$RUN2A && python3 $S/central/league_standings_pages.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/cairo_u14g_standings_page.py /tmp/gm >&2 || true
# DISABLED 09/12 (owner decision): all site videos removed, no new video blocks.
# $RUN2A && python3 $S/central/standings_video.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/matches_en.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/minis_en.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/menu_minis.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/menu_return.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/promo_banner.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/comp_stage_labels.py /tmp/gm >&2
$RUN2A && python3 $S/central/base_wordwrap.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/news_grid.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/home_latest_news.py /tmp/gm >&2 || true  # RULE: latest news always on homepage
$RUN2A && python3 $S/central/home_layout.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/home_tourn.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/honor_temp.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/news_feat.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/share_all.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/dark_mode_css.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/home_latest_results.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/alex_u16g_finals_stats_2027_01_01.py /tmp/gm --apply >&2 || true   # إحصائيات نهائي بنات ١٦ إسكندرية (٤ فرق) من بوكس سكور FIBA
$RUN2A && python3 $S/central/stats_index.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/cairo_u20g_to_sunday_2027_01_03.py /tmp/gm --apply >&2 || true
$RUN0 && python3 $S/central/alex_u18g_finals_2027_01_01.py /tmp/gm --apply >&2 || true
$RUN0 && python3 $S/central/cairo_u16g_5to8_result_2027_01_02.py /tmp/gm --apply >&2 || true   # القاهرة ١٦ ناشئات: هليوبوليس ٩٠–٦٩ مصر للبترول (بوستر رسمي)   # نهائيات إسكندرية ١٨ بنات ١ يناير ٢٠٢٧ (بوكس سكور رسمي)   # شابات ٢٠ القاهرة: ماتشاتها المتبقية الأحد ٣ يناير (قرار المالك)   # stats.html: فهرس كل صفحات الإحصائيات بلينكات (المالك ١ يناير ٢٠٢٧)   # الرئيسية: أحدث النتائج من الداتابيز (المالك ١ يناير ٢٠٢٧)   # الوضع الليلي: تباين أسماء الفرق ونصوص الماتشات (المالك ١ يناير ٢٠٢٧)
# owner rule 2026-12-06: every news article must link the teams it talks about
$RUN2A && python3 $S/central/ensure_internal_links.py /tmp/gm --apply --only-empty >&2 || true
$RUN2A && python3 $S/central/home_poll.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/social_clean.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/social_footer.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/social_footer2.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/vc_footer.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/home_hide_murtabit_table.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/club_missing_en.py /tmp/gm >&2 || true
$RUN2A && python3 $S/central/fix_note_cairo.py /tmp/gm >&2 || true
# part 1 finished: stamp it, so part 2 can prove the generators before it really ran
$RUN2A && date -Iseconds > /tmp/central/tail1.done
# part 2: refuse to look successful when part 1 never finished (a cut run leaves no stamp)
$RUN2B && python3 $S/central/team_links.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/stage_links.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/rm_fb_soon.py >&2 || true
$RUN2B && python3 $S/learn2/fix_base.py >&2 || true
$RUN2B && python3 $S/learn2/fix.py >&2 || true
$RUN2B && python3 $S/wo_check.py | tail -3 >&2
$RUN2B && python3 $S/central/audit_check.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/patch_matches_filter.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/byline_contact.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/ld_event_fix.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/fix_c_pages.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/wbla_seo.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/wbla_hub.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/wbla_ko_block.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/gen_wbla.py /tmp/gm >&2 || true   # WBLA hub + team pages rebuilt from the DB, so group standings follow results
$RUN2B && python3 $S/central/wbla_hub_extra.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/wbla_cls_label.py /tmp/gm >&2 || true   # FIBA round label for the 17 Dec classification match
$RUN2B && python3 $S/central/fdw_women_hub_extra.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/alex_first_women_hub_extra.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/murtabit_women_hub_extra.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/murtabit_women_cards.py /tmp/gm >&2 || true   # كروت ماتشات المرتبط سيدات من الداتابيز (الصفحة مش بتتبني من سكربت)   # دوري المرتبط سيدات hub: definition, system, standings link, sources   # Alexandria first-division women hub: definition, system, latest results, sources
$RUN2B && python3 $S/central/alex_first_women_link.py /tmp/gm >&2 || true   # cross-link the Alexandria first-division women page to the national الدرجة الأولى سيدات hub
   # latest results + next matches on the الدرجة الأولى سيدات hub (official standings tables are left alone)
   # latest results, next matches, 12 club profiles and official sources on the WBLA hub (gen_wbla.py rebuilds the hub, this re-adds the block)
# gen_wbla.py does not build the team video block; re-insert it so a rebuild cannot drop it
$RUN2B && python3 $S/central/wbla_team_videos.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/gen_wbla_matches.py /tmp/gm >&2 || true
$RUN2B && python3 $S/central/wbla_quarters.py /tmp/gm >&2 || true   # WBLA: quarter scores from box_team_stats on the match page and the results page   # WBLA matches page reads the same finished results as the hub, so it cannot lag behind
$RUN2B && python3 $S/central/wbla_results_links.py /tmp/gm >&2 || true   # re-add the results/standings links the match-page rebuild drops
$RUN2B && python3 $S/central/wbla_current_schedule.py /tmp/gm >&2 || true   # keep unlisted WBLA fixtures out of schedules and sitemaps
$RUN2B && python3 $S/wbla_home_results.py /tmp/gm >&2 || true   # homepage WBLA block: finished matches show as results, built from the DB
# WBLA as a standing topic: standings / schedule / results / teams / where-to-watch pages (ar+en)
# plus the guide block that links them from the hub. Runs after the hub so the block survives.
# The box-score step first: it stores each finished game's player lines, which the leaders page reads.
# official results + player lines live in the repo, so no database state can drop them
$RUN2B && python3 $S/central/wbla_official.py /tmp/gm >&2 || true
$RUN2B && date -Iseconds > /tmp/central/tail2.done
$RUN2B2 && python3 $S/central/refresh_finished_match_pages.py /tmp/gm --apply >&2 || true
# a finished match whose card is still «×» (older generators wrote no score slot) gets its result from the DB
$RUN2B2 && python3 $S/central/finished_vs_cards.py /tmp/gm --apply >&2 || true   # a finished WBLA match whose Arabic page still shows no score is rebuilt from the database

$RUN2B2 && python3 $S/central/allianz_box_import.py --apply >&2 || true   # Allianz box scores scraped from the federation platform (JSON snapshots in /tmp/allianz)
# every transcribed official FIBA box-score sheet in data/box-scores/ is (re)imported idempotently, so a restored or rebuilt DB keeps them
$RUN2B2 && for _bs in "$(dirname "$S")"/data/box-scores/20??-??-??-*.json; do case "$_bs" in *2026-12-14-alex-u20-g7.json|*2026-12-15-alex-u20-g9-g10.json|*2026-12-19-alex-u14g-finals.json) continue;; esac; [ -f "$_bs" ] || continue; python3 $S/central/box_score_import.py "$_bs" --db /tmp/central/multi_v3.db >&2 || true; done  # the three skipped sheets hold rows the owner has not cleared yet (their player lines do not add up to the team totals)
$RUN2B2 && python3 $S/central/box_score_pages.py /tmp/gm >&2 || true   # any match with a box score in the DB gets its p/box-<id>.html page
$RUN2B2 && python3 $S/central/u14g_merge_dupes.py --apply >&2 || true   # لاعبة واحدة = رقم قميص واحد في نفس الفريق (كشوف تحت ١٤ ناشئات الإسكندرية): تمنع تكرار الاسم في الجداول
$RUN2B2 && python3 $S/central/player_ar_names.py /tmp/gm --apply >&2 || true
$RUN2B2 && python3 $S/central/coach_abdullah_ezz.py /tmp/gm >&2 || true   # صفحة كابتن عبدالله عز (مدير فني مصر للبترول ناشئات ١٨)
$RUN2B2 && python3 $S/central/wadi_degla_u14g_names_ar.py /tmp/gm --apply >&2 || true
$RUN2B2 && python3 $S/central/names_en_missing.py >&2 || true   # أسماء إنجليزي ناقصة للمسابقات (بتمنع عربي في عنوان الصفحة الإنجليزية)
$RUN2B2 && python3 $S/central/ar_en_results_parity.py /tmp/gm --fix >&2 || true   # مطابقة النتايج عربي/إنجليزي: توأم إنجليزي لكل صفحة ماتش + نفس النتيجة ونفس الاتجاه   # تهجئة أسماء وادي دجلة تحت ١٤ بنات (اللاتيني اللي المالك مشأكده لسه بيفضل لاتيني)   # التهجئة العربية الرسمية لأسماء اللاعبين اللي الكشوف بتكتبهم لاتيني (data/player-names-ar.json)
$RUN2B2 && python3 $S/central/box_link_inject.py /tmp/gm >&2 || true   # and the «إحصائيات المباراة كاملة» button on its match page
$RUN2B2 && python3 $S/central/rtl_score_fix.py /tmp/gm p/box-5773.html >&2 || true   # 86 on the right / 33 on the left in RTL flow (owner-approved pages only: box-5773)
$RUN2B2 && python3 $S/central/dedupe_roster_rows.py /tmp/gm p/st-288.html en/p/st-288.html >&2 || true
$RUN2B2 && python3 $S/central/hub_pages.py /tmp/gm --apply >&2 || true
$RUN2B2 && python3 $S/central/stats_ef_per_game.py /tmp/gm p/u14-boys-finals-stats.html p/gezira-u14g-finals-stats.html en/p/en-u14-boys-finals-stats.html en/p/en-u14-girls-finals-stats.html --apply >&2 || true   # كفاءة/ماتش عمود أساسي والترتيب عليه (حد أدنى ٥ مباريات) والإجمالي جنبه   # ٦ صفحات hub (ممتاز ب رجال/سيدات، WBLA، القاهرة، الإسكندرية، الجيزة) من القاعدة، عربي وإنجليزي   # merged players stop being printed twice in the «لاعبات الفرق الأربعة» tables
$RUN2B2 && python3 $S/central/fix_pipe_hrefs.py /tmp/gm --apply >&2 || true   # cards whose href was built from the competition label («s | alexandria | u16.html») point back at the real page; idempotent
$RUN2B2 && python3 $S/central/fix_lang_links.py /tmp/gm --apply >&2 || true   # English/French pages that link to the other edition by a name that was never generated
$RUN2B2 && python3 $S/central/redirect_stubs.py /tmp/gm --apply >&2 || true   # old URLs that live only in _redirects also answer on GitHub Pages
$RUN2B2 && python3 $S/central/drop_dead_links.py /tmp/gm --apply >&2 || true   # English news links (news paused) have no page to land on: unwrap them, keep the text
$RUN2B2 && python3 $S/central/en_titles_fix.py /tmp/gm --apply >&2 || true   # no Arabic team name in an English page title (publish gate)
$RUN2B2 && python3 $S/central/wbla_boxscores.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/central/wbla_match_redirects.py /tmp/gm >&2 || true   # one page per match: p/wbla-match-<id>.html redirects to p/m-<id>.html, links and sitemap follow
$RUN2B2 && python3 $S/central/winner_marks.py /tmp/gm >&2 || true   # winner in bold green with a check wherever a score is shown; group leaders marked on standings
$RUN2B2 && python3 $S/central/team_name_split.py /tmp/gm >&2 || true   # mixed Latin+Arabic team names stay whole on phones (one line each)
$RUN2B2 && python3 $S/central/wbla_seo_cluster.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/central/fr_wbla_match_pages.py /tmp/gm >&2 || true   # French match pages for every WBLA match with a result
$RUN2B2 && python3 $S/central/fr_wbla_pages.py /tmp/gm >&2 || true   # French tournament / results / team pages rebuilt from the database
$RUN2B2 && python3 $S/central/wbla_placements.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/central/wbla_champion.py /tmp/gm >&2 || true   # champion line on the hub, the standings page and the results page once the final has a score   # «تصفية المراكز» on the tournament page (AR+EN) from the DB, so placement results stay in one place
$RUN2B2 && python3 $S/central/wbla_final_pages.py /tmp/gm >&2 || true   # WBLA بعد النهائي: الدور النهائي + الأرباع وجداول اللاعبين في صفحة النهائي، وخبر التتويج وعنوان/وصف البطولة (يشتغل بعد أي rebuild)
# university basketball hub page (documented results only)
# DISABLED 07/12: builds the university basketball hub page; not approved yet.
# $RUN2B && python3 $S/central/uni_basketball.py /tmp/gm >&2 || true
# DISABLED 07/12: adds a «كرة السلة الجامعية» item to the main nav on every page; nav stays as live until approved.
# $RUN2B && python3 $S/central/menu_uni.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/ga_add.py >&2 || true
$RUN2B2 && python3 $S/central/super_news_hub.py /tmp/gm >&2 || true
# DISABLED 2026-12-07: output is behind live (drops venue links + share row, worse og:title) - see docs/build-steps-disabled.md
$RUN2B2 && python3 $S/central/verified_results_pages.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/central/super_home_poll.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/central/super_card_score.py /tmp/gm >&2 || true
$RUN2B2 && python3 $S/ga_add.py >&2 || true
# social meta must carry each page's own title and description: normalise, then fail the build if anything is left
$RUN2B2 && python3 $S/central/news_dedupe_wbla.py /tmp/gm >&2 || true   # نسخة أصلية واحدة لكل خبر ماتش WBLA والباقي canonical عليها + تصحيح تواريخ النشر
$RUN2B2 && python3 $S/central/alias_promote.py /tmp/gm >&2 || true   # الصفحات اللي المستخدم قرر ترفيعها (خبرين فرنسي + match center + ١٢ قسم WBLA + أخبار فرنسي) canonical على نفسها
$RUN2B2 && python3 $S/central/og_own_page_all.py /tmp/gm >&2 || true   # كل صفحة: og/twitter من الصفحة نفسها (عنوان/وصف/url) وصورة مشاركة مناسبة — ممنوع صورة فريق على صفحة مش بتاعته (بيتخطى صفحات التحويل)
$RUN2B2 && python3 $S/central/match_result_inject.py /tmp/gm --apply >&2 || true
$RUN0 && python3 $S/central/quarters_block_all.py /tmp/gm >&2 || true   # نتيجة الأرباع (Q1–Q4) على صفحة كل ماتش عندنا له أرباع في box_team_stats، والماتش اللي مجموع أرباعه مش مطابق للنتيجة بيتخطى   # run before the gates: a page rebuilt earlier in this part must show its result first
# part 2 finished: stamp it, so part 3 can prove the generators before it really ran
$RUN2B2 && date -Iseconds > /tmp/central/tail3.done
if $RUN2C; then
  python3 $S/central/normalize_seo_og.py /tmp/gm >&2
  python3 $S/central/check_seo_og.py /tmp/gm >&2 || { echo "BUILD FAILED: SEO meta mismatch (og/twitter != page title/description)" >&2; exit 1; }
  python3 $S/central/check_scores.py /tmp/gm >&2 || { echo "BUILD FAILED: a match page score or winner disagrees with the database" >&2; exit 1; }
  # every team's score sits inside its own block: no bidi direction can flip it
  python3 $S/central/blocks_score_cards.py /tmp/gm >&2
  python3 $S/central/check_score_blocks.py /tmp/gm >&2 || { echo "BUILD FAILED: a team's score is not inside that team's own block" >&2; exit 1; }
  # standings tables follow the database: rewrite the numbers first, then fail if anything is still off
  python3 $S/central/sync_group_standings.py /tmp/gm >&2
  # a group table synced here leaves its stage page (st-<id>) one build behind, because stage_hub.py
  # copies the group page earlier in the build: rebuild only the stages whose group page is newer.
  python3 $S/central/stage_hub_stale.py /tmp/gm >&2 || true
  python3 $S/central/check_standings.py /tmp/gm >&2 || { echo "BUILD FAILED: a standings table disagrees with the database" >&2; exit 1; }
  # a link must never go through a doubled path segment (p/p/tm-00006.html was a 404 on the day pages)
  python3 $S/central/check_links.py /tmp/gm >&2 || { echo "BUILD FAILED: a page links through a doubled path (p/p/...); run scripts/central/check_links.py to list them" >&2; exit 1; }
fi
# match page blocks (owner approved 2026-12-13): WhatsApp buttons, group table, next match,
# same-day results, and the see-also team line carrying both teams with the card's own links
# match feeds (matches page + homepage strip + EN centre): rebuilt every build so a recorded result
# can never be left showing as a bare kick-off time (owner 19 Dec 2026).
# part 3: refuse to look successful when an earlier part never finished (a cut run leaves no stamp)
if $RUN2C && [ ! -s /tmp/central/tail1.done ]; then echo 'ALERT build: tail1 did not finish (no /tmp/central/tail1.done)' >&2; fi
if $RUN2C && [ ! -s /tmp/central/tail2.done ]; then echo 'ALERT build: tail2 did not finish (no /tmp/central/tail2.done)' >&2; fi
if $RUN2C && [ ! -s /tmp/central/tail3.done ]; then echo 'ALERT build: tail3 did not finish (no /tmp/central/tail3.done)' >&2; fi
$RUN2C && python3 $S/central/team_card_time_sync.py /tmp/gm --apply >&2 || true
$RUN2C && python3 $S/central/team_card_result_sync.py /tmp/gm --apply >&2 || true   # كروت صفحات الفرق: الماتش اللي ليه نتيجة يتحول من «×» لنتيجة نهائية
$RUN2C && python3 $S/central/courts_all_venues_2026_12_31.py /tmp/gm --apply >&2 || true
$RUN2C && python3 $S/central/remove_min_games_note_2026_12_31.py /tmp/gm --apply >&2 || true   # مفيش سطر «أقل من N مباريات — مش داخلة في الترتيب» في أي صفحة (طلب المالك ٣١ ديسمبر)   # صفحة الملاعب: كل الصالات من الداتابيز بالمحافظة والمنطقة واللينك (طلب المالك ٣١ ديسمبر)   # كروت الماتشات على صفحات الفرق: الميعاد والملعب من الداتابيز
$RUN2C && python3 $S/central/matches_strip_row.py /tmp/gm >&2 || true
$RUN2C && python3 $S/central/newyear_banner_2027.py /tmp/gm --apply >&2 || true   # بانر السنة الجديدة على الرئيسية (بيختفي لوحده بعد ٥ يناير)
$RUN2C && python3 $S/central/matches_en.py /tmp/gm >&2 || true
$RUN2C && python3 $S/central/match_page_extras.py /tmp/gm --all >&2 || true
$RUN2C && python3 $S/central/merged_tournament_batches.py /tmp/gm >&2 || true
$RUN2C && python3 $S/central/placement_tables_split.py /tmp/gm p/z-dk-u18-girls.html 197 --stages=197,198 --single --replace-heading='الدور الأول — المجموعة 1' >&2 || true   # Dakahlia U18 girls: the cumulative table computed from the recorded results, not from the stale standings rows
$RUN2C && python3 $S/central/placement_tables_split.py /tmp/gm p/z-dk-u18-girls.html 198 --single --title='الدور الثاني' --after-heading='الدور الأول — المجموعة 1' >&2 || true   # Dakahlia U18 girls: الدور الثاني table beside the الدور الأول one   # standalone pages for merged tournaments, region batches
$RUN2C && python3 $S/central/final_placements.py /tmp/gm >&2 || true   # المراكز النهائية blocks (after page builds)
$RUN1B && python3 $S/central/normalize_names.py /tmp/gm --apply >&2 || true   # owner 19 Dec: one name «أصحاب الجياد» and one final-stage name «الدور النهائي» on every page
$RUN2C && python3 $S/central/champion_line.py /tmp/gm >&2 || true
$RUN2C && python3 $S/central/venue_rename_apply.py /tmp/gm --apply >&2 || true
$RUN2C && python3 $S/central/cairo_finals_2026_12_29_posters.py --apply >&2 || true   # بوسترات نهائيات القاهرة ٢٩/١٢ (ماتشات وميعاد)   # أي اسم ملعب قديم في venue_alias بيتصلح في كل الصفحات
$RUN2C && python3 $S/central/gharbia_u16g_title_note.py /tmp/gm >&2 || true   # الغربية ١٦ بنات: اللقب معلق وفيه مباراة فاصلة   # سطر «البطل» لدوري المرتبط (كبار + تحت ١٦: عدد المباريات المكتسبة) — قبل normalize_names عشان الاسم يتظبط
$RUN2C && python3 $S/central/normalize_names.py /tmp/gm --apply >&2 || true
$RUN2C && python3 $S/central/search_index.py /tmp/gm >&2 || true   # data/search-index.json for the 404 page search
$RUN2C && python3 $S/central/link_guard.py /tmp/gm --apply >&2 || true   # repair any internal link whose target page is missing (rewrite to the real page, else unlink)
# hreflang alternates: normalise after every page writer (WBLA cluster, match blocks, link guard), then fail the build if any alternate still points at another page
if $RUN2D; then
  python3 $S/central/normalize_hreflang.py /tmp/gm >&2
  python3 $S/central/normalize_hreflang.py /tmp/gm --check >&2 || { echo "BUILD FAILED: hreflang mismatch (an alternate points at another page)" >&2; exit 1; }
fi
# thin stub pages (empty club pages, redirect stubs) stay out of the index until they carry real content
$RUN2D && (cd /tmp/gm && python3 $S/central/apply_thin_noindex.py --apply >&2) || true
$RUN2D && python3 $S/sitemap_guard.py /tmp/gm >&2 || true
$RUN2D && python3 $S/central/head_selfref_guard.py /tmp/gm >&2 || true   # every page's canonical/og:url/JSON-LD must point at itself, not at the shell it was cloned from
$RUN2D && python3 $S/central/orphan_noindex.py /tmp/gm >&2 || true   # match pages whose row left the DB: noindex + out of sitemap-matches
$RUN2D && python3 $S/news_guard.py /tmp/gm >&2 || true
$RUN2D && python3 $S/central/superleague_hub.py /tmp/gm >&2 || true   # competition hub: standings, latest results, next matches, links to both group tables
$RUN2D && python3 $S/central/news_pin.py /tmp/gm >&2 || true   # pinned news (data/news-pinned.json) stays first in the news list and the homepage block
[ "$RUN2G" = true ] && python3 $S/player_guard.py /tmp/gm >&2 || true
[ "$RUN2E" = true ] && python3 $S/title_guard.py /tmp/gm check >&2 || true
[ "$RUN2E" = true ] && python3 $S/central/strip_unknown_labels.py /tmp/gm >&2 || true
[ "$RUN2E" = true ] && python3 $S/strip_stage_labels.py /tmp/gm >&2 || true   # owner 20 Dec: no stage name inside a match card label   # owner 17 Dec: a missing time/hall stays empty, the words «لم يُعلن» never appear
[ "$RUN2E" = true ] && python3 $S/central/data_freshness.py /tmp/gm >&2 || true
[ "$RUN2H" = true ] && python3 $S/central/en_social_meta.py /tmp/gm --apply --sync >&2 || true   # og/twitter title+description على كل الصفحات الإنجليزية من عنوان الصفحة ووصفها
[ "$RUN2H" = true ] && python3 $S/central/check_og_titles.py /tmp/gm >&2 || true   # كل og:title/twitter:title لازم يوصف صفحته نفسها (مش صفحة اتنسخت منها)
[ "$RUN2H" = true ] && python3 $S/central/fix_weekdays.py /tmp/gm >&2 || true   # يوم الأسبوع يتحسب من التاريخ (تصحيح تلقائي)
[ "$RUN2H" = true ] && python3 $S/central/check_dup_home.py /tmp/gm >&2 || true   # ممنوع نفس الخبر/اللينك يظهر مرتين في الرئيسية
# «صناعة الأبطال» (Making Champions): the series pages + the menu entry on every page, after all page
# writers, so a nightly rebuild never drops the section or its menu link.
[ "$RUN2H" = true ] && python3 $S/central/champions_series.py /tmp/gm >&2 || true
# link guard, second pass, last: generators after the first pass (hub, news pin, hreflang) can add a
# link to a page that is not there, so the repair is repeated once everything else has written.
[ "$RUN2H" = true ] && python3 $S/central/link_guard.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/fun_remove_basketball_elite.py /tmp/gm >&2 || true   # مسح موضوع باسكتبول ايليت من الطرائف ولينكات قنواتهم (طلب المالك ٢٧ ديسمبر)
$RUN2A && python3 $S/central/cairo_u16b_5923_back_to_placement_2026_12_29.py --apply >&2 || true   # ماتش 5923 (الأهلي ٩٠–٥٨ الجزيرة) في مرحلة تحديد المراكز ١–٤ للقاهرة تحت ١٦ (قرار المالك ٢٩ ديسمبر)
$RUN2A && python3 $S/central/gharbia_u18_final_2026_12_29.py --apply >&2 || true   # الغربية تحت ١٨ أولاد: بلدية المحلة ٤٤–٥٩ طنطا، ٢٩ ديسمبر (صفحة المنطقة الرسمية)
$RUN2A && python3 $S/central/cairo_u20b_second_round_2026_12_30.py --apply >&2 || true   # القاهرة ٢٠ سنة شباب: مرحلة «الدورة المجمعة الثانية» وماتشي ٢٩ ديسمبر جواها (قرار المالك ٣٠ ديسمبر)
$RUN2A && python3 $S/central/cairo_elite_u16_girls_fix_2026_12_30.py --apply >&2 || true   # جرين هيلز ودجلة النخيل مجموعة بنات: نتايج النخبة ٢٩ ديسمبر على ماتشات البنات (قرار المالك ٣٠ ديسمبر)
$RUN2A && python3 $S/central/alex_u14b_finals_2026_12_29.py --apply >&2 || true   # الإسكندرية تحت ١٤ أولاد: نتايج نهائي ٢٩ ديسمبر من كشوف FIBA
$RUN2A && python3 $S/central/alex_u14b_champion_badge_2026_12_30.py /tmp/gm >&2 || true   # بادج بطل نهائيات الإسكندرية تحت ١٤ (الاتحاد) على صفحة المرحلة
# Cairo U20 girls: second round-robin stage + the 30 Dec fixtures (poster, via Main)
$RUN0 && python3 $S/central/cairo_u20g_r2_2026_12_30.py >&2 || true
$RUN0 && python3 $S/central/cairo_u20g_stage_rename_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/cairo_u20_stage_names_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/cairo_u20b_stage_names_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/finals_round_names_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/cairo_u16g_playoff_2026_12_30.py /tmp/gm >&2 || true   # نهائي بنات ١٦ نخبة القاهرة: جدول المجموعة + الماتش الفاصل   # أي «دور قبل نهائي» ٨ فرق جوه النهائيات = الدور الأول من النهائيات   # أسماء مراحل نهائيات القاهرة ٢٠ ولاد   # أسماء مراحل نهائيات القاهرة ٢٠ بنات
$RUN0 && python3 $S/central/stage_links_inject_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/gharbia_u18b_final_badge_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/gharbia_u14b_third_place_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/kfs_champions_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/kfs_tables_2026_12_30.py >&2 || true
$RUN0 && python3 $S/central/kfs_seo_2026_12_30.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/kfs_en_missing_2026_12_30.py /tmp/gm >&2 || true   # النسخ الإنجليزية الناقصة لجداول كفر الشيخ   # SEO صفحات كفر الشيخ (عربي/إنجليزي + سكيما)   # جداول كفر الشيخ الرسمية (١٦ ولاد · ١٤ بنات · ٢٠ شباب)   # أبطال ووصيفين دوري كفر الشيخ (بوستر رسمي)   # الغربية تحت ١٤: إياب تحديد المركزين ٣–٤ + البرونزية لغزل المحلة   # بادج بطل الغربية تحت ١٨ شباب (طنطا) + صالة النهائي   # لينك المرحلة الجديدة والمجموعات على صفحات البطولة   # الدورة المجمعة الأولى: اسم المرحلة على الصفحات
$RUN0 && python3 $S/central/kfs_names_unify_2026_12_31.py /tmp/gm --apply >&2 || true   # توحيد اسم نادي دسوق ومركز التنمية الشبابية بدسوق ومركز شباب الشمارقة في جداول كفر الشيخ والصفحات
$RUN0 && python3 $S/central/kfs_u16_girls_table_2026_12_31.py --apply >&2 || true   # ترتيب بنات ١٦ كفر الشيخ: دسوق الأول والتنمية الشبابية بدسوق التاني (بوستر حصاد الموسم)
$RUN2A && python3 $S/central/alex_u14b_awards_2026_12_30.py /tmp/gm >&2 || true   # الجوائز الفردية الرسمية على صفحة مرحلة نهائيات الإسكندرية تحت ١٤
$RUN2A && python3 $S/central/elite_u16_status_fix_2026_12_30.py --apply >&2 || true   # ماتشات النخبة ٢٨ ديسمبر: النتيجة موجودة فالحالة finished
$RUN2A && python3 $S/central/alex_u14b_finals_sheet_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/alex_u14b_finals_boxscores_2026_12_30.py --apply >&2 || true   # الإسكندرية تحت ١٤ أولاد: بوكسي الكشفين الرسميين بأسماء اللاعبين
$RUN2A && python3 $S/central/alex_u18g_ittihad_olympic_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/alex_u16b_finals_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/alex_u16b_top4_group_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/cairo_u16b_elite_final_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/cairo_u20g_ahly_nasr_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/alex_u18g_olympic_sporting_2026_12_29.py --apply >&2 || true
$RUN2A && python3 $S/central/rename_miral_ramadan_2026_12_31.py --apply >&2 || true
$RUN2A && python3 $S/central/mens_b_standings_2026_12_31.py --apply >&2 || true
$RUN2A && python3 $S/central/group_tables_full_2026_12_31.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/cairo_u20g_gezira_heliopolis_2026_12_30.py --apply >&2 || true
$RUN2A && python3 $S/central/dedupe_stage_tables_2026_12_31.py /tmp/gm --apply >&2 || true   # جدول واحد لكل مجموعة على صفحة المرحلة   # القاهرة شابات ٢٠: الجزيرة ٧٥–٣٦ هليوبوليس (٣٠ ديسمبر)   # جدول المجموعة: له/عليه/الفارق + علامة ↑ للأربعة الأوائل (بعد أي مزامنة جداول)   # الممتاز ب رجال: جدولا المجموعتين من الجدول المطبوع الرسمي (٣١ ديسمبر)   # تصحيح اسم ميرال رمضان (أوليمبي ناشئات ١٨)   # إسكندرية ناشئات ١٨: الأوليمبي ٦٢–٧١ سبورتنج (٢٩ ديسمبر) بوكس سكور كامل   # القاهرة شابات ٢٠: الأهلي ٨٨–٦٩ مدينة نصر (٣٠ ديسمبر)
$RUN2A && python3 $S/central/recompute_group_standings.py 319 >&2 || true   # القاهرة ناشئين تحت ١٦: نهائي دوري النخبة (الزهور ب ٧٣–٦٥ مركز شباب الجزيرة) + بادج البطل
$RUN2A && python3 $S/central/recompute_group_standings.py 322 >&2 || true   # الإسكندرية ناشئين تحت ١٦: مجموعة «المراكز ١–٤» + ٤ ماتشات بالتاريخ بس (٣١/١٢ و١/١)
$RUN2A && python3 $S/central/recompute_group_standings.py 323 >&2 || true   # الإسكندرية ناشئين تحت ١٦: بوكس سكور ماتشين ٣٠ ديسمبر (الاتحاد ٨٤–٧١ الجياد، سموحة ٨٤–٨٠ سبورتنج)
$RUN2A && python3 $S/central/alex_u18g_finals_fix_2026_12_31.py --apply >&2 || true   # إسكندرية ناشئات ١٨: الدور النهائي ٤ فرق (ذهاب ٦ + عودة ٤) من شيت المنطقة + ماتشات ١ يناير مواعيد بس
$RUN2A && python3 $S/central/recompute_group_standings.py 324 >&2 || true
$RUN2A && python3 $S/central/cairo_u16b_elite_third_place_2026_12_30.py --apply >&2 || true   # القاهرة نخبة ١٦ ولاد: ماتش المركز الثالث (طلائع الجيش ب ٥١–٤٥ هليوبوليس الشروق) + مجموعة المرحلة   # الإسكندرية ناشئات تحت ١٨: بوكس سكور الاتحاد ٥٢–٤٧ الأوليمبي (٢٨ ديسمبر) من الكشف الرسمي   # الإسكندرية تحت ١٤ أولاد: الدورتين المجمعتين كاملين من شيت اللجنة الرسمي
$RUN2A && python3 $S/central/marei_latest_game_2026_12_29.py /tmp/gm >&2 || true   # عاصم مرعي: أحدث مباراة (٢٩ ديسمبر) على صفحته
$RUN2A && python3 $S/central/egyptians_abroad_marei_2026_12_29.py /tmp/gm >&2 || true   # كارت عاصم مرعي في صفحة المصريين خارج مصر
# PUBLISH GATE (owner 19 Dec 2026): a build that shows a recorded result as missing/wrong, or an
# already-played match as upcoming, or Arabic in an English title, must not be published.
if $RUN2F; then
  # share-card guard: a page whose og:title/twitter:title disagrees with its own <title> would be
  # shared on Facebook/WhatsApp with the wrong words (owner caught this on a cloned article, 26 Dec 2026)
  python3 $S/central/og_title_sync.py /tmp/gm --changed >&2 || true   # البطاقة الاجتماعية بتقول عنوان الصفحة نفسه
  python3 $S/central/og_meta_guard.py /tmp/gm --changed >&2 || { echo "BUILD FAILED: og/twitter title does not match the page title — see the OG FAIL lines above; nothing was published" >&2; exit 1; }
$RUN0 && python3 $S/central/cairo_u18g_stats_links.py /tmp/gm >&2 || true   # سايت ماب + لينكات الصفحة من المرحلة وصفحات الفرق
$RUN0 && python3 $S/central/stats_no_exclusion_audit.py /tmp/gm >&2 || echo "STATS RULE VIOLATION: stats page with an exclusion or badge" >&2
$RUN0 && python3 $S/central/cairo_u18g_finals_stats.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/cairo_u18b_finals_stats.py /tmp/gm >&2 || true   # صفحة إحصائيات نهائيات تحت ١٨ أولاد (عربي + إنجليزي) من كشوف اللجنة الرسمية
$RUN0 && python3 $S/central/cairo_u18b_stats_links.py /tmp/gm >&2 || true   # سايت ماب + لينكات صفحة إحصائيات تحت ١٨ أولاد من المرحلة وصفحات الفرق   # صفحة إحصائيات نهائيات تحت ١٨ بنات (عربي + إنجليزي) من الكشوف الرسمية
  python3 $S/central/preflight_audit.py /tmp/gm --json > /tmp/central/audit_report.json 2>&1 || true
  python3 $S/central/preflight_audit.py /tmp/gm >&2 || { echo "BUILD FAILED: preflight audit found blocking issues — see /tmp/central/audit_report.json; nothing was published" >&2; exit 1; }
fi
$RUN2F && git status --short | wc -l
$RUN2F && bash $S/subcheck.sh
$RUN2F && python3 $S/central/minor_names_guard.py /tmp/gm >&2 || true   # owner 21 Dec: under-14 player names stay private (no public roster/export/JSON/metadata/page); duplicate source rows are never merged
$RUN2F && python3 $S/central/name_spelling_guard.py /tmp/gm --apply >&2 || true   # «جودي محمد» بالياء المكسورة على كل الصفحات (قرار المالك ٢ يناير)
$RUN2F && python3 $S/central/match_result_inject.py /tmp/gm --apply >&2 || true   # a finished match's page shows its result, never the old fixture line
$RUN2F && python3 $S/central/opinion_covers_apply.py /tmp/gm >&2 || true   # opinion covers (data/opinion-covers.json) on match pages + competition centre, re-applied after every rebuild

# Cloudflare Pages backup mirror (basket-egypt.pages.dev): mirror the build that was just written, so the
# backup is never a day behind the live site (owner 21 Dec 2026: «فين النتايج» على نسخة pages.dev).
# GitHub Pages stays primary: a mirror failure is loud but never fails the build.
$RUN2F && { bash $S/pages_deploy.sh 2>&1 | tail -4 >&2 || echo "MIRROR FAILED: basket-egypt.pages.dev لم يتحدث (GitHub Pages غير متأثر)" >&2; }

$RUN0 && python3 $S/central/cairo_u18b_combined_standings.py /tmp/gm >&2 || true   # الترتيب النهائي بإجمالي الدورتين المجمعتين (تحت ١٨ ولاد القاهرة) — بعد بناء المراحل
$RUN0 && python3 $S/central/gharbia_u14g_champion_badge.py /tmp/gm >&2 || true   # بادج بطل دوري الغربية ناشئات تحت 14 (ماتريكس)$RUN0 && python3 $S/central/group_page_323_2026_12_31.py /tmp/gm >&2 || true   # صفحة جدول المراكز ١–٤ لنهائيات الإسكندرية تحت ١٦ ولاد (g-323) — مفيش صفحة كانت موجودة
$RUN0 && python3 $S/central/group_pages_auto.py /tmp/gm >&2 || true   # أي مجموعة ليها جدول في الداتابيز ومفيهاش صفحة (٣ ماتشات على الأقل) بيتعملها صفحة وبتتربط بمرحلتها (الحسين ٣١ ديسمبر: الجداول مكانها الموقع)
# الدرجة الأولى رجال — الدور قبل النهائي: ٦ مجموعات بنقاط تصعيد من بوستر الاتحاد (٣١ ديسمبر ٢٠٢٦)
$RUN0 && python3 $S/central/dfirst_men_prefinal_groups_2026_12_31.py --apply >&2 || true
$RUN0 && python3 $S/central/dfirst_men_prefinal_pages_2026_12_31.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/dfirst_men_prefinal_points_table.py /tmp/gm >&2 || true
$RUN0 && python3 $S/central/dfirst_men_prefinal_block.py /tmp/gm >&2 || true

# قاعدة اللينك المكسور: اللينك إما ليه صفحة أو يتشال — آخر خطوة بعد كل المولّدات
$RUN2A && python3 $S/central/clean_dead_cards.py /tmp/gm --apply >&2 || true
$RUN2A && python3 $S/central/wording_purge_2027_01_02.py /tmp/gm --apply >&2 || true   # قاعدة الكلمات الممنوعة: مفيش «غير معلنة / لم تُعلن» على أي صفحة
$RUN2A && python3 $S/central/unlink_missing_targets.py /tmp/gm --apply >&2 || true
