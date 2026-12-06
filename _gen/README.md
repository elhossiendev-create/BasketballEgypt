# Card rule (site-wide)

Every article page must have a 1200x630 share card that matches that page and its language.

1. One card per article. Two different articles never share a card.
   AR and EN versions of the same story are two different articles: each gets its own card in its own language.
2. An English article always uses an English card (English text in the image). An Arabic article always uses an Arabic card.
3. Card file naming: `img/<slug>.jpg` for AR, `img/<slug>-en.jpg` for EN, where `<slug>` is the article slug
   without the `news-` / `en-news-` prefix. Never point an article at another article's card.
4. Card design: 1200x630, brand colours #E8590C / #1B2A41 / #FFF4E8, site name and egybasketball.com in the footer bar.
5. Set all four references together: `og:image`, `twitter:image`, the `image` field in the JSON-LD `NewsArticle`, and the
   lead `<img>` in the body (when the body image is a card rather than a real photo).
6. `og:url` must equal the canonical URL, and `og:title` / `og:description` must describe this page, not the template it was built from.

## Check before every deploy

    python3 _gen/audit_cards.py /path/to/site

Exit code 1 means at least one violation. The script reports:

- an image used by more than one canonical URL (the shared-card bug)
- an Arabic card used on an English page (or the reverse)
- a missing `og:image`, `og:url` that differs from canonical, or a card file that does not exist

Generic defaults `img/og-default-ar.jpg` (Arabic pages) and `img/coach-team.jpg` (English pages) are allowed to repeat,
because they are language-matched placeholders rather than article cards. `_gen/cards.py` holds the helpers used by the
builders (`card_for(lang, slug)`, `apply_card(html, url, lang)`).
