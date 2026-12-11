# WBLA 2026 as a standing topic (11 December 2026)

Owner request (11 Dec 2026, 20:02): anyone searching for the tournament, Al Ahly, a match, a
result, a date, a schedule, the standings or a live stream should find a route into the site,
in Arabic and English, with the tournament's own names and the names people actually search.

## The pages

The tournament hub (`p/wbla-2026.html`, `en/p/wbla-2026.html`) keeps the summary; the questions
people search for now have their own pages, each paired with its English twin:

| Arabic | English | Question it answers |
| --- | --- | --- |
| `p/wbla-2026-standings.html` | `en/p/en-wbla-2026-standings.html` | ترتيب المجموعات / التأهل / أصحاب المركز الثالث |
| `p/wbla-2026-schedule.html` | `en/p/en-wbla-2026-schedule.html` | جدول المباريات / مواعيد الأهلي / موعد النهائي |
| `p/wbla-2026-results.html` | `en/p/en-wbla-2026-results.html` | النتائج |
| `p/wbla-2026-teams.html` | `en/p/en-wbla-2026-teams.html` | الفرق والأندية المشاركة |
| `p/wbla-2026-watch.html` | `en/p/en-wbla-2026-watch.html` | أين تُشاهد البطولة |

Builder: `scripts/central/wbla_seo_cluster.py ROOT` — idempotent, reads the database and
`wbla_team_data.py`, runs in `scripts/daily.sh` immediately after `gen_wbla.py` (so the hub's
guide block survives the rebuild). It also adds the ten URLs to `sitemap-pages.xml`.

Every page is a link target from the hub's guide block and from the other pages, and every team,
match and group name in them links to its own page.

## Rules applied

- **The site does not stream.** `wbla-2026-watch.html` says so plainly and points at the
  official online broadcaster (Okapi Sports Network, every game live plus full replays) and at
  the YouTube feed collected by RubaiSport. It never implies the site carries a stream or video.
- **No attribution to FIBA in visible text** (owner instruction, 11 Dec 2026 18:05). The
  generators now say «السجل الرسمي للبطولة» / «الجهة المنظمة» / «بيانات البطولة» and the English
  pages say "official tournament news", "tournament data", "the organiser". Historical
  competition names that contain FIBA (`FIBA Africa Champions Cup Women` and so on) are the
  official names of those seasons and stay as they are in the champions table.
- **Times are Cairo time (UTC+2)**, as published; the official games page displays UTC, which is
  two hours behind — that is why the same tip-off reads 13:30 there and 15:30 here.
- **Scores come from the database only.** Match 4864 (Ferroviário de Maputo 83-36 FireBall,
  11 Dec) was entered into `matches` from the official match page so the hub, the standings and
  the results page all carry it; the match page already carried it by hand.

## Still open

- Player leaderboards (هدافات / إحصاءات لاعبات): the per-game stats from the official sheets sit
  in the match pages, not in the database, so an aggregated page would be built from one game.
  Store the box scores in the database first, then the leaders page can grow by itself.
- Knockout games (17-20 December) appear automatically on the schedule page as dates; each game
  gets its page and score once the pairing is known and the match row exists in the database.
