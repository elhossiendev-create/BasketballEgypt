# «طلبات لعب مقبولة» على صفحة اللاعبين

الصفحة `p/gb-players.html` (والتوأم `en/p/en-gb-players.html`) بتجيب الطلبات المقبولة من مخزن الدليل
(basket-directory KV، المفاتيح `a:`) عن طريق `functions/api/play-accepted.js`.

- المقبول = الحالة `contacted` (زر القبول في لوحة الدليل). أي سجل حالته `new` أو اتمسح يختفي من الصفحة.
- سجل فيه `hidden: true` كمان بيتخفي.
- اللي بيطلع: الاسم الأول + المنطقة + الأيام + السن بالسنين. مفيش تليفون ولا إيميل ولا اسم عائلة.
- الصفحة بتنادي `https://basket-egypt.pages.dev/api/play-accepted` (مش `/api/...` نسبي) لأن
  egybasketball.com مستضافة على GitHub Pages ودي صفحات ستاتيك — مفيش Functions عليها.

لو الـendpoint رجّع `no_store` يبقى ربط `DIR` في مشروع Cloudflare Pages (basket-egypt) اتمسح.
الربط الحالي: `REG` = basket-registrations، `DIR` = basket-directory.
