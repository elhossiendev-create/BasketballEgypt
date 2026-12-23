# -*- coding: utf-8 -*-
"""Mark placement-group tables as «الدورة المجمعة الأولى» and drop champion/qualification wording.

Owner rule via Main (21 Dec 2026): the placement groups 1–4 and 5–8 are played over two round
robins, so a table from the first one must say so, and no table that still has a second round
may carry «بطل» or «تأهل».

Usage: placement_first_round_note.py ROOT PAGE [PAGE ...]
Idempotent: a page already carrying the marker is left alone.
"""
import html
import os
import re
import sys

NOTE = ('<!--first-round-note--><p class="frn" style="font-size:13px;color:#1B2A41;background:#FFF4E8;'
        'border:1px solid #E8590C;border-radius:10px;padding:8px 12px;margin:8px 0 14px">'
        'الدورة المجمعة الأولى — لسه فيه دورة مجمعة تانية بعدها، والترتيب ده مش نهائي.</p>')
HEAD = re.compile(r'(<h3[^>]*>المراكز [^<]{1,12}</h3>)')


def clean(text):
    # drop sentences that call a table a champion/qualification while a second round is pending
    out = re.sub(r'<p class="rrt-note"[^>]*>(?:(?!</p>).)*?(بطل|تأهل)(?:(?!</p>).)*?</p>', '', text, flags=re.S)
    return out


REMOVE = '--remove' in sys.argv   # owner 23 Dec 2026: the second round-robin is running, so the note goes


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/'); args = args[1:]
    for rel in args:
        p = os.path.join(root, rel)
        s = open(p, encoding='utf-8').read()
        before = s
        s = clean(s)
        if REMOVE:
            s2 = re.sub(r'<!--first-round-note-->.*?</p>', '', s, flags=re.S)
            if s2 != s:
                open(p, 'w', encoding='utf-8').write(s2)
                print('note removed', rel)
            else:
                print('no note', rel)
            continue
        if '<!--first-round-note-->' not in s:
            if HEAD.search(s):
                s = HEAD.sub(lambda m: m.group(1) + NOTE, s)
            else:
                # group page: note under the intro paragraph
                m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
                if m:
                    s = s[:m.end()] + NOTE + s[m.end():]
        if s != before:
            open(p, 'w', encoding='utf-8').write(s)
            print('noted', rel)
        else:
            print('unchanged', rel)


if __name__ == '__main__':
    main()
