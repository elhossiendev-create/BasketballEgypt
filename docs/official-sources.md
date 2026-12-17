# مصادر رسمية لجمع النتائج — Egy Basketball

آخر تحديث: ١٧ ديسمبر ٢٠٢٦. كل لينك هنا اتفتح واتأكد. أي مصدر جديد يتضاف هنا الأول قبل استخدامه.
قاعدة: مصدر رسمي أو نادي رسمي فقط. ممنوع صفحات تجميع/مجهولة، وممنوع فيسبوك، وممنوع التخمين (تاريخ/صالة/اسم فريق/نتيجة).

## ١) منصة الاتحاد المصري (Genius Sports / EGEBL)
- صفحة الجدول العامة: https://ebl.web.geniussports.com/competitions/?cu=EGEBL/schedule
- صفحة الترتيب العامة: https://ebl.web.geniussports.com/competitions/?cu=EGEBL/standings
- شكل لينك مسابقة واحدة (يتغيّر الرقم):
  `https://ebl.web.geniussports.com/?p=9&WHurl=%2Fcompetition%2F<ID>%2Fschedule`
- المسابقات المستخدمة:
  - 50668 — Allianz Super League 26 (دوري السوبر المصري رجال)
  - 50055 — Egypt Martabet League "Men" (دوري المرتبط رجال)
  - 50118 — Egypt Martabet League "Women" (دوري المرتبط سيدات)
  - 50643 — Egypt Super Cup "Men" (كأس السوبر رجال)
- ملاحظات: الجدول بيعرض الملعب باسم النادي صاحب الأرض، والوقت «12:00 AM» معناه إن التوقيت **لسه مش معلن**. الموقع محتاج متصفح (JS) — `web_fetch` بيرجع صفحة فاضية.
- تغطية المنصة: المسابقات الكبيرة للرجال/السيدات بس — **مفيش نتايج مناطق للناشئين/الناشئات** عليها.

## ٢) الاتحاد المصري لكرة السلة
- https://egypt.basketball/ (الموقع الرسمي — أخبار وبيانات)
- ملاحظة: صفحات /results و/matches و/games رجّعت 404 قبل كده؛ الاعتماد على الأخبار والبيانات.

## ٣) فيبا (البطولات القارية)
- WBLA 2026 مباريات: https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games
- صفحة مباراة: `https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games/<gameid>-<CODE1>-<CODE2>`
- ملاحظة: محتاجة متصفح؛ `web_fetch` بيرجع أسماء الأيام بس.

## ٤) منطقة الإسكندرية — كشوف رسمية على درايف (قراءة فقط، ممنوع أي تعديل)
- 16 ناشئات: ملف `16بنات.xlsx` — id `1LtC_2CxjzNtQaryU6z3K3dxqUt0teIff`
- 16 ناشئين: ملف `16اولاد.xlsx` — id `1eGGoiFq9k6WxNi5n6nS-uWKLetWLh_oR`
- 16 ناشئين (نسخة 26-27): id `1wMEsrapyxM61JIHRhEI9ZXf0sv8U-zLe9R_Rc5P0SQ8`
- 14 ناشئات: id `1IpyWyt5Ayf0ts9uDfxM6kp-ItX_Zg4_u_GFb9CLPN04`
- 18 ناشئات: id `1-riorjTfhuIH9EQqvo3IfqoKVwSds5QlILJDI55NUys`
- ملاحظة: الكشوف مكتوبة يوم/شهر، وخلايا كتير مخزّنة مقلوبة (٥/١٢ بتظهر 2026-05-12). مفيش عمود توقيت.

## ٥) مصادر محتاجة تأكيد قبل الاستخدام
- مواقع أندية رسمية (مثال ذكره المستخدم: zohourclub.net قسم «المباريات والنتائج») — لسه ما اتأكدتش من اللينك الداخلي.
- صفحات مناطق القاهرة/الغربية/الشرقية/الجيزة/السويس الرسمية — غالبًا على فيسبوك (ممنوع)، فمحتاجة بديل رسمي.

## ٧) شيت لجنة مسابقات منطقة الدقهلية ودمياط (مصدر رسمي معتمد من المستخدم ١/١٢/٢٠٢٦)
- Spreadsheet id: `1cXr_vi6TtXeEBYHX1Q6vPLkJIef0yXk70t-2yJofD2g`
- القراءة: `tools google-sheets read-range --spreadsheet-id <ID> --range 'A1:O600' --include values` (الحد ١٠٠٠٠ خلية للقراءة).
- السكربت المعتمد للمزامنة: `scripts/central/dk_sync_strict2.py /tmp/dk_full.csv --db /tmp/central/multi_v3.db --apply --out /tmp/dk_sync_strict2.json`
- **١٧ ديسمبر ٢٠٢٦:** القراءة رجّعت HTTP 403 PERMISSION_DENIED — الحساب المتصل مش عنده صلاحية على الشيت دلوقتي (كان شغال ١٦ ديسمبر). المزامنة متوقفة لحد ما الصلاحية ترجع.

## ٦) سجل الجولات
- ١٧ ديسمبر ٢٠٢٦ (أول جولة بعد تعليمات المستخدم): اتفحصت منصة الاتحاد (٤ مسابقات) + فيبا WBLA + بحث ويب. اتسجل: صالات جولة ١٨ ديسمبر بالسوبر (٦٩ ماتش)، نتائج نهائيات القاهرة ٢٠ سنة (٢ ماتش)، الجزيرة ٦٢–٧٠ الزهور، نهائيات الإسكندرية ١٤ ناشئات (٢ ماتش)، هليوبوليس ٨٨–٥٤ سموحة.
