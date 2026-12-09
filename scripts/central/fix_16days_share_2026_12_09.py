# -*- coding: utf-8 -*-
# 16 Days dossier: move the share row (<!--SHR--> block) from outside the card back INSIDE the
# article card, right after the contact line (.byc) for day pages, and after the byline for the hubs.
# Also replace the two emoji glyphs (U+1F4F2 WhatsApp, U+1F517 copy link) with inline SVG so the
# icons render on every device/font set. Idempotent: skips a file whose SHR already sits inside a div.
import glob, re, sys

WA_SVG = ("<svg viewBox='0 0 24 24' width='13' height='13' fill='currentColor' aria-hidden='true' "
          "style='vertical-align:-2px;margin-inline-end:5px'><path d='M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.4 "
          "1.3 4.8L2 22l5.4-1.3c1.3.7 2.9 1.1 4.6 1.1 5.5 0 10-4.5 10-10S17.5 2 12 2Zm0 18.2c-1.6 0-3-.4-4.3-1.2"
          "l-.3-.2-3.2.8.9-3.1-.2-.3A8.2 8.2 0 0 1 12 3.8c4.5 0 8.2 3.7 8.2 8.2s-3.7 8.2-8.2 8.2Z'/></svg>")
LINK_SVG = ("<svg viewBox='0 0 24 24' width='13' height='13' fill='currentColor' aria-hidden='true' "
            "style='vertical-align:-2px;margin-inline-end:5px'><path d='M10.6 13.4a1 1 0 0 1 0-1.4l1.4-1.4a1 1 0 0 1 "
            "1.4 1.4l-1.4 1.4a1 1 0 0 1-1.4 0Zm-3.5 6.5a4 4 0 0 1-2.8-6.9l2.8-2.8a4 4 0 0 1 5.7 0 1 1 0 1 1-1.4 1.4 "
            "3 3 0 0 0-4.3 0l-2.8 2.8a3 3 0 0 0 4.3 4.3l1.4-1.4a1 1 0 0 1 1.4 1.4l-1.4 1.4a4 4 0 0 1-2.9 1.2Z"
            "m10.3-10.3a1 1 0 0 1-1.4 0 3 3 0 0 0-4.3 0l-1.4 1.4a1 1 0 0 1-1.4-1.4l1.4-1.4a5 5 0 0 1 7.1 0 1 1 0 0 1 0 1.4Z"
            "m-2.1 6.2a1 1 0 0 1 1.4-1.4 3 3 0 0 0 4.3-4.3 1 1 0 0 1 1.4-1.4 5 5 0 0 1-7.1 7.1Z'/></svg>")

def depth_before(s, i):
    return len(re.findall(r'<div\b', s[:i])) - len(re.findall(r'</div>', s[:i]))

def icons(block):
    block = block.replace('<button type="button" class="cp"', '<button type="button" class="cp"')
    block = block.replace('>📲 ', '>' + WA_SVG + ' ')
    block = block.replace('data-l="🔗 ', 'data-l="')
    block = block.replace('>🔗 ', '>' + LINK_SVG + ' ')
    return block

def fix(path, anchor_kind):
    s = open(path, encoding='utf-8').read()
    i = s.find('<!--SHR-->')
    if i < 0:
        return path, 'no-shr'
    if depth_before(s, i) > 0:
        return path, 'already-inside'
    j = s.find('</script>', i)
    if j < 0:
        return path, 'no-script-end'
    block = icons(s[i:j + len('</script>')])
    block = block.replace('<div class="nsh">', '<div class="nsh" style="margin-top:18px">', 1)
    rest = s[:i] + s[j + len('</script>'):]

    if anchor_kind == 'byc':
        m = re.search(r'<div class="byc"[^>]*>.*?</div>', rest, re.S)
    else:
        m = re.search(r'<div class="byline">.*?</div>', rest, re.S)
    if not m:
        return path, 'no-anchor'
    out = rest[:m.end()] + '\n' + block + rest[m.end():]
    open(path, 'w', encoding='utf-8').write(out)
    return path, 'moved'

day_files = sorted(glob.glob('/tmp/gm/p/16days-day-*.html')) + sorted(glob.glob('/tmp/gm/en/p/en-16days-day-*.html'))
hub_files = ['/tmp/gm/p/16-days-activism.html', '/tmp/gm/en/p/en-16-days-activism.html']
for f in day_files:
    print(fix(f, 'byc'))
for f in hub_files:
    print(fix(f, 'byline'))
