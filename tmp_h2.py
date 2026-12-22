# -*- coding: utf-8 -*-
import io, re
s = io.open('/tmp/gm/p/t-tm-00006.html', encoding='utf8').read()
hs = [re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', h)).strip() for h in re.findall(r'<h2[^>]*>(.*?)</h2>', s, re.S)]
for h in hs:
    print('-', h[:95])
print('count', len(hs))
print('has cairo u14 girls section:', any('القاهرة' in h and '14' in h for h in hs))
