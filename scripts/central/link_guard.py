# Link guard: repair internal links that point at pages which do not exist.
# Usage: link_guard.py [ROOT] [--apply]
#  * a broken link is rewritten to the page that actually exists (same name, same language
#    first, then the twin language, then a match-id fallback to the canonical page)
#  * when nothing exists, the anchor is unwrapped (text kept) or the src tag dropped
#  * never touches external URLs, mailto/tel, fragments, or anything inside <script>/<style>
# Safe to run every night: it only changes links whose target is missing.
import os, re, sys, json, collections
from urllib.parse import urlsplit, unquote

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm'
APPLY = '--apply' in sys.argv
SKIP_DIRS = ('/.git', '/_gen', '/docs', '/scripts', '/admin', '/preview_news')


def exists(p):
    if not p.startswith('/'):
        return False
    fs = os.path.join(ROOT, unquote(p).lstrip('/'))
    if p.endswith('/') or os.path.isdir(fs):
        return os.path.exists(os.path.join(fs, 'index.html'))
    return os.path.exists(fs)


def candidates(path, srcdir):
    name = path.rsplit('/', 1)[-1]
    bare = name[3:] if name.startswith('en-') else name
    out = []
    if path in ('/p', '/p/'):
        return ['/']
    m = re.match(r'^(?:en-)?m-(\d+)\.html$', name)
    if m:
        out.append('/p/m-%s.html' % m.group(1))
    if srcdir.startswith('/en'):
        order = ['/en/p/en-' + bare, '/en/p/' + bare, '/p/en-' + bare, '/p/' + bare]
    elif srcdir.startswith('/fr'):
        order = ['/fr/p/' + bare, '/en/p/en-' + bare, '/en/p/' + bare, '/p/' + bare]
    elif srcdir.startswith('/alex'):
        order = [srcdir + '/' + bare, '/alex/p/' + bare, '/alex-en/p/en-' + bare,
                 '/en/p/en-' + bare, '/en/p/' + bare, '/p/' + bare]
    else:
        order = ['/p/' + bare, '/p/en-' + bare, '/en/p/en-' + bare, '/en/p/' + bare]
    out += order
    parts = path.strip('/').split('/')
    if len(parts) > 1:
        out.append('/' + '/'.join(parts[1:]))
    if name.endswith(('.js', '.css', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.mp4', '.json')):
        out += ['/js/' + name, '/assets/' + name, '/img/' + name, '/media/' + name,
                '/responsive/' + name, '/data/' + name]
    seen, res = set(), []
    for c in out:
        if c in seen or c == path:
            continue
        seen.add(c)
        res.append(c)
    return res


def fix(path, srcdir):
    if exists(path):
        return (path, 'ok')
    for c in candidates(path, srcdir):
        if exists(c):
            return (c, 'fixed')
    return (None, 'unlink')


ANCHOR = re.compile(r'<a\b([^>]*)>', re.I)
ATTR = re.compile(r'\b(href)\s*=\s*(["\'])(.*?)\2', re.I | re.S)
SRCTAG = re.compile(r'<(script|link|img|source|video|audio|iframe|use)\b[^>]*\b(src|href)\s*=\s*(["\'])(.*?)\3[^>]*>', re.I | re.S)
BASE = re.compile(r'<base\b[^>]*href\s*=\s*["\']([^"\']+)["\']', re.I)
SCRIPTBLOCK = re.compile(r'<(script|style)\b.*?</\1>', re.I | re.S)


def split_raw(raw):
    raw = raw.strip()
    if not raw or raw.startswith(('#', '//')):
        return None
    sp = urlsplit(raw)
    if sp.scheme in ('mailto', 'tel', 'javascript', 'data'):
        return None
    if sp.scheme in ('http', 'https'):
        if sp.netloc.lower() not in ('egybasketball.com', 'www.egybasketball.com'):
            return None
        p = sp.path or '/'
    else:
        p = sp.path
        if not p:
            return None
    suffix = ('?' + sp.query if sp.query else '') + ('#' + sp.fragment if sp.fragment else '')
    return (p, suffix)


def main():
    log = []
    files = []
    for dp, dn, fn in os.walk(ROOT):
        rp = '/' + os.path.relpath(dp, ROOT)
        if any(rp.startswith(s) for s in SKIP_DIRS) or '/.git' in dp:
            continue
        for f in fn:
            if f.endswith('.html'):
                files.append('/' + os.path.relpath(os.path.join(dp, f), ROOT))
    changed = 0
    for rel in files:
        fs = os.path.join(ROOT, rel.lstrip('/'))
        txt = open(fs, encoding='utf-8', errors='replace').read()
        orig = txt
        srcdir = os.path.dirname(rel)
        bm = BASE.search(txt)
        base = urlsplit(bm.group(1)).path.rstrip('/') if bm else ''

        def resolve(p):
            if p.startswith('/'):
                return p
            return os.path.normpath(os.path.join(base or srcdir, p))

        def deprefix(t):
            def rep(m):
                attr, q, raw = m.group(1), m.group(2), m.group(3)
                mm = re.search(r'(?:https?://|mailto:|tel:)', raw)
                if not mm or mm.start() == 0:
                    return m.group(0)
                return '%s=%s%s%s' % (attr, q, raw[mm.start():], q)
            return re.sub(r'(href|src)=(["\'])((?:\.\./|[A-Za-z0-9_.-]+/)+(?:https?://|mailto:|tel:)[^"\']*)\2', rep, t)

        txt = deprefix(txt)
        blocked = [(m.start(), m.end()) for m in SCRIPTBLOCK.finditer(txt)]

        def in_block(i):
            for a, b in blocked:
                if a < i < b:
                    return True
            return False

        out, pos = [], 0
        for m in ANCHOR.finditer(txt):
            if m.start() < pos or in_block(m.start()):
                continue
            am = ATTR.search(m.group(1))
            if not am:
                continue
            raw = am.group(3)
            if any(c in raw for c in ('+', '${', '{{')):
                continue
            n = split_raw(raw)
            if not n:
                continue
            p, suffix = n
            p = resolve(p)
            if not p.startswith('/'):
                p = '/' + p
            new, kind = fix(p, srcdir)
            if kind == 'ok':
                continue
            close = txt.find('</a>', m.end())
            if close == -1:
                continue
            inner = txt[m.end():close]
            if '<a' in inner.lower():
                continue
            if kind == 'fixed':
                newraw = new + suffix
                newattr = am.group(1) + '=' + am.group(2) + newraw + am.group(2)
                out.append(txt[pos:m.start()])
                out.append('<a' + m.group(1).replace(am.group(0), newattr) + '>')
                pos = m.end()
                log.append({'file': rel, 'old': raw, 'new': newraw, 'kind': 'rewrite'})
            else:
                out.append(txt[pos:m.start()])
                out.append(inner)
                pos = close + 4
                log.append({'file': rel, 'old': raw, 'new': '', 'kind': 'unlink'})
        out.append(txt[pos:])
        txt = ''.join(out)

        def srcrep(m):
            if in_block(m.start()):
                return m.group(0)
            attr, q, raw = m.group(2), m.group(3), m.group(4)
            n = split_raw(raw)
            if not n:
                return m.group(0)
            p, suffix = n
            p = resolve(p)
            if not p.startswith('/'):
                p = '/' + p
            new, kind = fix(p, srcdir)
            if kind == 'ok':
                return m.group(0)
            if kind == 'fixed':
                log.append({'file': rel, 'old': raw, 'new': new + suffix, 'kind': 'src-rewrite'})
                return m.group(0).replace('%s=%s%s%s' % (attr, q, raw, q), '%s=%s%s%s' % (attr, q, new + suffix, q))
            log.append({'file': rel, 'old': raw, 'new': '', 'kind': 'src-drop'})
            return ''

        txt = SRCTAG.sub(srcrep, txt)
        if txt != orig:
            changed += 1
            if APPLY:
                open(fs, 'w', encoding='utf-8').write(txt)
    print('files', len(files), 'changed', changed, 'edits', len(log),
          dict(collections.Counter(x['kind'] for x in log)))
    json.dump(log, open('/tmp/link_guard_log.json', 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
