# -*- coding: utf-8 -*-
"""Generate the AR + EN profile pages for published «ارجع للعب» players.

Every published player (KV has pub:<id> and prof:<id>) must have
p/gb-player-<id>.html and en/p/en-gb-player-<id>.html, because the players list
links each card to those files. Nothing generated them before, so each newly
approved player got a dead link.

The page body is copied verbatim from an existing player page (the template),
only the id and the display name are substituted. No phone, no email, no age.

Usage:
  python3 scripts/central/gen_gb_players.py            # create missing pages + report
  python3 scripts/central/gen_gb_players.py --dry-run  # report only
"""
import json, os, sys, urllib.parse, urllib.request

TOK = open(os.path.expanduser('~/.vault/cloudflare-api-token-basket-egypt-directory-ac90cc/password')).read().strip()
ACC = 'abbaf8b8a64822be51b9d7f961efe48a'
KV = '8b899935b8274aea83e50f286e78f9f7'   # basket-registrations
ROOT = os.environ.get('GM_ROOT', '/tmp/gm')
B = 'https://api.cloudflare.com/client/v4/accounts/%s/storage/kv/namespaces/%s/' % (ACC, KV)
H = {'Authorization': 'Bearer ' + TOK}

TPL_ID = '001796481983784-ij3jxj'          # complete AR/EN page pair used as the template
TPL_AR = os.path.join(ROOT, 'p', 'gb-player-%s.html' % TPL_ID)
TPL_EN = os.path.join(ROOT, 'en', 'p', 'en-gb-player-%s.html' % TPL_ID)


def kv_keys():
    out, cur = [], None
    while True:
        u = B + 'keys?limit=1000' + ('&cursor=' + urllib.parse.quote(cur) if cur else '')
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H)))
        out += [k['name'] for k in d['result']]
        cur = (d.get('result_info') or {}).get('cursor')
        if not cur:
            return out


def kv_get(name):
    u = B + 'values/' + urllib.parse.quote(name, safe='')
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H)).read().decode())
    except Exception:
        return None


def names(rec):
    full = str(rec.get('name') or '').strip()
    nick = full.split()[0] if full else ''
    sur = str(rec.get('surname') or '').strip()
    display_full = (nick + ' ' + sur).strip() if sur and sur != nick else full
    return nick, display_full


def render(tpl_path, pid, nick, full):
    s = open(tpl_path, encoding='utf-8').read()
    s = s.replace(TPL_ID, pid)
    tnick = 'عمران'
    tfull = 'عمران سرور'
    for old, new in ((tfull, full), (tnick, nick),
                     (urllib.parse.quote(tfull), urllib.parse.quote(full)),
                     (urllib.parse.quote(tnick), urllib.parse.quote(nick))):
        if old and new and old != new:
            s = s.replace(old, new)
    return s


def fix_en_title(s, full):
    """The template's EN title is generated from the file name ('En Gb Player <id> | ...').
    Replace it with the player's name."""
    import re
    t = '%s | Player profile | Egy Basketball' % full
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % t, s, count=1)
    s = re.sub(r'(<meta[^>]*property="og:title"[^>]*content=")[^"]*"', r'\g<1>%s"' % t, s, count=1)
    s = re.sub(r'(<meta[^>]*name="twitter:title"[^>]*content=")[^"]*"', r'\g<1>%s"' % t, s, count=1)
    return s


def sitemap_add(pid, day):
    """Keep sitemap-pages.xml in step: one AR and one EN url per player page."""
    sp = os.path.join(ROOT, 'sitemap-pages.xml')
    if not os.path.exists(sp):
        return
    s = open(sp, encoding='utf-8').read()
    if pid in s:
        return
    ar = '<url><loc>https://egybasketball.com/p/gb-player-%s.html</loc><lastmod>%s</lastmod></url>' % (pid, day)
    en = '<url><loc>https://egybasketball.com/en/p/en-gb-player-%s.html</loc><lastmod>%s</lastmod></url>' % (pid, day)
    anchor = '<url><loc>https://egybasketball.com/p/gb-player-%s.html</loc>' % TPL_ID
    i = s.find(anchor)
    if i >= 0:
        j = s.find('</url>', i) + len('</url>')
        s = s[:j] + '\n' + ar + s[j:]
    anchor2 = '<url><loc>https://egybasketball.com/en/p/en-gb-player-%s.html</loc>' % TPL_ID
    i2 = s.find(anchor2)
    if i2 >= 0:
        j2 = s.find('</url>', i2) + len('</url>')
        s = s[:j2] + '\n' + en + s[j2:]
    open(sp, 'w', encoding='utf-8').write(s)


def main():
    dry = '--dry-run' in sys.argv
    keys = kv_keys()
    have = set(keys)
    ids = sorted(k[5:] for k in keys if k.startswith('play:'))
    pub = [i for i in ids if ('pub:' + i) in have and ('prof:' + i) in have]
    made, skipped_noconsent, existing, no_tpl = [], [], [], []
    for i in pub:
        rec = kv_get('play:' + i) or {}
        ar = os.path.join(ROOT, 'p', 'gb-player-%s.html' % i)
        en = os.path.join(ROOT, 'en', 'p', 'en-gb-player-%s.html' % i)
        if rec.get('consent_profile') is not True:
            skipped_noconsent.append(i)
            continue
        if os.path.exists(ar) and os.path.exists(en):
            existing.append(i)
            continue
        nick, full = names(rec)
        if not nick:
            skipped_noconsent.append(i)
            continue
        if not dry:
            open(ar, 'w', encoding='utf-8').write(render(TPL_AR, i, nick, full))
            open(en, 'w', encoding='utf-8').write(fix_en_title(render(TPL_EN, i, nick, full), full))
            import datetime
            sitemap_add(i, datetime.date.today().isoformat())
        made.append((i, nick, full))
    print('published=%d existing=%d generated=%d no_consent=%d' % (len(pub), len(existing), len(made), len(skipped_noconsent)))
    for i, n, f in made:
        print('  + %s  %s (%s)' % (i, n, f))
    for i in skipped_noconsent:
        print('  ! no consent_profile or no name: %s' % i)
    return made, skipped_noconsent


if __name__ == '__main__':
    main()
