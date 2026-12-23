# p/matches.html (and its English twin) carry today's and tomorrow's games plus what is still to
# come. Blocks left over from a finished competition or from a single past matchday are removed
# here: the finished games keep their own pages and their results pages.
# Usage: matches_page_cleanup.py ROOT [YYYY-MM-DD]
import re, sys, os, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TODAY = (datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2
         else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date())
PAGES = ('p/matches.html', 'en/p/en-matches.html')

# marker -> the last day the block is still current; it is removed from the first day after
DAY_BANNERS = {
    '<!--CAIRO-U16G-R2-DEC08-->': datetime.date(2026, 12, 8),
    '<!--CAIRO-U18G-SUPER-FINALS-->': datetime.date(2026, 12, 13),
}
# whole competition blocks that are finished and belong on their own tournament pages
DONE_BLOCKS = (('<!--WBLA-M-START-->', '<!--WBLA-M-END-->'),)
# The v2 design layer hides the site's matches strip (#ms-top) because the homepage now carries a
# new tabbed block. This page has no replacement block, so the strip stays visible here: without it
# the page is a bare day index with no games on it.
SHOW = ('<style data-ms-show="1">#ms-top,.ms-top{display:block!important}</style>')
DAY_LINK = re.compile(r'<a\b[^>]*href="day-(\d{4}-\d\d-\d\d)\.html"[^>]*>.*?</a>', re.S)


def prune_day_index(s, today):
    """The «مباريات حسب اليوم» index lists day pages: keep today onwards, drop the past."""
    i = s.find('<!--DAYS-->')
    j = s.find('<!--/DAYS-->', i)
    if i < 0 or j < 0:
        return s
    block = s[i:j]

    def keep(m):
        try:
            d = datetime.date.fromisoformat(m.group(1))
        except ValueError:
            return m.group(0)
        return m.group(0) if d >= today else ''

    new = DAY_LINK.sub(keep, block)
    return s[:i] + new + s[j:]

for rel in PAGES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    before = len(s)
    for a, b in DONE_BLOCKS:
        s = re.sub(re.escape(a) + r'.*?' + re.escape(b), '', s, flags=re.S)
    for mark, last in DAY_BANNERS.items():
        if TODAY > last:
            s = re.sub(re.escape(mark) + r'.*?</p></div>', '', s, flags=re.S)
    s = prune_day_index(s, TODAY)
    if 'data-ms-show="1"' not in s and '<!--MS-->' in s:
        s = s.replace('<!--MS-->', SHOW + '<!--MS-->', 1)
    if len(s) != before:
        open(p, 'w', encoding='utf-8').write(s)
        print('matches cleanup: %s -%d bytes' % (rel, before - len(s)))
print('matches cleanup: done for', TODAY.isoformat())
