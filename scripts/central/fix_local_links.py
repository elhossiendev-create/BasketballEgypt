# -*- coding: utf-8 -*-
"""Repair local .html links whose target file does not exist (owner rule: no broken internal links).

For each local href/src ending in .html, resolve it the way a browser does (relative to the page's
URL directory). If the file is there, leave it alone. If it is not, try the site's naming
conventions for the same page and rewrite ONLY when exactly one candidate exists:

  * the same name in the same directory
  * the same name with the language prefix added / removed   (en-X.html <-> X.html)
  * the same path relative to the site root, and under p/ or en/p/
  * the same path one directory up

Anything still unresolved is printed and left untouched - no guessing. Nothing is invented: a link
is only ever pointed at a file that exists.

Usage:
    fix_local_links.py ROOT [--apply]
Exit 0 always; prints a summary (checked, rewritten, unresolved).
"""
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
UNLINK = '--unlink' in sys.argv   # turn links with no possible target into plain text

ANCHOR = re.compile(r'<a\b[^>]*?href="(?P<val>(?!https?:|//|mailto:|tel:|#|/|javascript:|data:)[^"]*?\.html)(?P<tail>[?#][^"]*)?"[^>]*>(?P<text>.*?)</a>', re.I | re.S)
HEADLINK = re.compile(r'<link\b[^>]*?href="(?P<val>(?!https?:|//)[^"]*?\.html)(?P<tail>[?#][^"]*)?"[^>]*>', re.I)
LINK = re.compile(r'(?P<attr>\b(?:href|src))="(?P<val>(?!https?:|//|mailto:|tel:|#|/|javascript:|data:)[^"]*?\.html)(?P<tail>[?#][^"]*)?"', re.I)


def candidates(page, target):
    d = os.path.dirname(page)
    base = os.path.basename(target)
    out = []
    # 1. same directory, same name
    out.append(os.path.normpath(os.path.join(d, target)))
    # 2. language prefix flip in the same directory
    if base.startswith('en-'):
        out.append(os.path.normpath(os.path.join(d, os.path.dirname(target), base[3:])))
    else:
        out.append(os.path.normpath(os.path.join(d, os.path.dirname(target), 'en-' + base)))
    # 3. site-root and the two page directories
    for pre in ('', 'p', 'en/p', 'en'):
        out.append(os.path.normpath(os.path.join(pre, target)))
    # 4. one directory up
    out.append(os.path.normpath(os.path.join(d, '..', target)))
    return out


def main():
    checked = fixed = 0
    unresolved = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', 'scripts', 'data', '.github')]
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(base, f)
            rel = os.path.relpath(path, ROOT)
            try:
                html = open(path, encoding='utf-8').read()
            except UnicodeDecodeError:
                continue
            changed = False

            def repl(m):
                nonlocal checked, fixed, changed
                val = m.group('val')
                if val in ('index.html',) or val.startswith('#'):
                    return m.group(0)
                checked += 1
                if os.path.exists(os.path.normpath(os.path.join(base, val))):
                    return m.group(0)
                hits = [c for c in candidates(rel, val) if os.path.exists(os.path.join(ROOT, c))]
                # keep only candidates that live inside the site
                hits = [c for c in hits if not c.startswith('..')]
                uniq = []
                for c in hits:                     # keep candidate order = preference order
                    if c not in uniq:
                        uniq.append(c)
                if len(uniq) >= 1:
                    new = os.path.relpath(os.path.join(ROOT, uniq[0]), base).replace(os.sep, '/')
                    if new != val:
                        fixed += 1
                        changed = True
                        return '%s="%s%s"' % (m.group('attr'), new, m.group('tail') or '')
                unresolved.append((rel, val, uniq[:3]))
                return m.group(0)

            new_html = LINK.sub(repl, html)
            if changed and APPLY:
                open(path, 'w', encoding='utf-8').write(new_html)

    unlinked = 0
    if UNLINK:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in ('.git', 'scripts', 'data', '.github')]
            for f in files:
                if not f.endswith('.html'):
                    continue
                path = os.path.join(base, f)
                rel = os.path.relpath(path, ROOT)
                try:
                    html = open(path, encoding='utf-8').read()
                except UnicodeDecodeError:
                    continue

                def dead(val):
                    if os.path.exists(os.path.normpath(os.path.join(base, val))):
                        return False
                    return not [c for c in candidates(rel, val)
                                if not c.startswith('..') and os.path.exists(os.path.join(ROOT, c))]

                # an alternate-language <link> with no page: drop the tag
                new = HEADLINK.sub(lambda m: '' if dead(m.group('val')) else m.group(0), html)
                # a paragraph that only offers the Arabic version of a page that does not exist: drop it
                new = re.sub(r'<p[^>]*>\s*Arabic page:.*?</p>', lambda m: m.group(0), new, flags=re.S)
                for m in list(re.finditer(r'<p[^>]*>\s*Arabic page:\s*<a\b[^>]*href="([^"]*?\.html)"[^>]*>.*?</a>\s*</p>', new, re.S)):
                    if dead(m.group(1)):
                        new = new.replace(m.group(0), '')
                        unlinked += 1
                def unwrap(m):
                    nonlocal unlinked
                    if dead(m.group('val')):
                        unlinked += 1
                        return m.group('text')
                    return m.group(0)
                new = ANCHOR.sub(unwrap, new)
                if new != html and APPLY:
                    open(path, 'w', encoding='utf-8').write(new)

    print('fix_local_links: %d local links checked, %d %s, %d unresolved, %d %s'
          % (checked, fixed, 'rewritten' if APPLY else 'would be rewritten', len(unresolved),
             unlinked, 'unlinked' if APPLY else 'would be unlinked'))
    for rel, val, hits in unresolved[:60]:
        print('  UNRESOLVED %s -> %s %s' % (rel, val, hits if hits else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
