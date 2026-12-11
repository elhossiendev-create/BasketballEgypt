# دوري منطقة الجيزة — درجة أولى رجال 2026/2027

Tournament id **128**, stage **262** (الدوري, league). Page: `p/z-gz-men-senior.html`
(region-4 page name convention from `comp_link._cfg`, so every team/club page links to it).

## What the page carries

Final order only, from `imported_standings` (rank + team_name, all numeric columns NULL):

1. صيد الدقي — البطل (اللقب بالمركز الأول في الجدول)
2. نيو جيزة
3. 6 أكتوبر

`tournament_champion`: «بطل دوري منطقة الجيزة درجة أولى رجال 2026/2027: صيد الدقي».

No match results, no scores, no dates, and no final-match page: the title was decided by the
table. The word «نهائي» appears only inside «الترتيب النهائي».

## Individual awards — deliberately not published

The zone's own post and the press disagree on the names (حسن ياسر vs حسين ياسر,
فؤاد سعد vs فؤاد أحمد, محمود سعد as MVP vs no MVP). Main, 11 Dec 05:46: keep them off the
page until the user sends the honours poster.

## Sources

- Giza zone announcement (via Main, 11 Dec 05:45 and 05:46).
- Press, read via Main 11 Dec 05:46: اليوم السابع 9 Dec, رادار مصر, فاصل نيوز, الملعب, مصر تلاتين.

## Missing, and not invented

- The two final-round results (صيد الدقي × نيو جيزة, 6 أكتوبر × الترسانة) are **not in the DB**
  (no Giza men's senior competition existed before id 128) and no source for them was found,
  so nothing was recorded.

## Scripts

- `scripts/central/gen_giza_men.py` — writes the page and re-inserts its card into `p/z-giza.html`
  (the region hub is rebuilt by `zone_home.py`, which runs earlier in `scripts/daily.sh`).
