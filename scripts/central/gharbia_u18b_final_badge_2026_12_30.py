# -*- coding: utf-8 -*-
"""Owner's poster via Main (30 Dec 2026): the Gharbia region U18 boys final is طنطا 59 – 44 بلدية المحلة,
Tuesday 29 Dec 2026, 20:00, صالة نادي طنطا, and طنطا is the champion of the region.

Match 5937 already carries the result (بلدية المحلة 44 – 59 طنطا أ); this adds the venue the poster
names and writes the champion line on the stage page as a marked block, so a rebuild never
duplicates it. Idempotent. Usage: gharbia_u18b_final_badge_2026_12_30.py [ROOT]
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
STAGE, MATCH, VENUE = 222, 5937, 168      # 168 = نادي طنطا
START, END = '<!--champ-badge-start-->', '<!--champ-badge-end-->'
BADGE = (START +
         '<div class="champ" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
         'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
         '🏆 بطل منطقة الغربية ناشئين تحت ١٨ سنة 2026/2027: طنطا'
         '<div style="font-weight:600;margin-top:6px">النهائي: طنطا ٥٩ – ٤٤ بلدية المحلة — الثلاثاء ٢٩ ديسمبر ٢٠٢٦ · صالة نادي طنطا</div>'
         '<div style="font-weight:600;margin-top:4px;color:#5a4632">كما أعلنت منطقة الغربية: طنطا أنهت التمهيدي والنهائي بالعلامة الكاملة بدون أي هزيمة.</div>'
         '</div>' + END)

c = sqlite3.connect(DB)
c.execute('update matches set venue_id=? where id=?', (VENUE, MATCH))
c.commit()
print('venue set on m-%d' % MATCH)

p = os.path.join(ROOT, 'p/st-%d.html' % STAGE)
s = io.open(p, encoding='utf8').read()
s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
if not m:
    print('no anchor in st-%d' % STAGE); sys.exit(1)
s = s[:m.end()] + BADGE + s[m.end():]
io.open(p, 'w', encoding='utf8').write(s)
print('badge written on p/st-%d.html' % STAGE)
