import { j, preflight, clean } from './_lib.js';

const TYPES = ['مدرب','حكم','إداري','نادي','أكاديمية','ملعب','غير ذلك'];

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const name = clean(d.name, 80);
  const type = clean(d.type, 30);
  const gov = clean(d.gov, 40);
  const contact = clean(d.contact, 40);
  const email = clean(d.email, 120);
  const bio = clean(d.bio, 600);
  const consent = d.consent === true;

  if (name.length < 3) return j({ ok: false, error: 'الاسم مطلوب (3 حروف على الأقل)' }, 400);
  if (!TYPES.includes(type)) return j({ ok: false, error: 'اختار النوع' }, 400);
  if (gov.length < 2) return j({ ok: false, error: 'المحافظة مطلوبة' }, 400);
  if (!/^[0-9+\-\s()]{8,20}$/.test(contact)) return j({ ok: false, error: 'رقم التواصل غير صحيح' }, 400);
  if (email && !/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email)) return j({ ok: false, error: 'البريد غير صحيح' }, 400);
  if (!consent) return j({ ok: false, error: 'لازم توافق على حفظ البيانات' }, 400);
  if (d.minor === true) return j({ ok: false, error: 'التسجيل للمتقدمين 18 سنة أو أكتر فقط' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rlKey = 'rl:' + ip + ':' + hour;
  const used = parseInt(await env.REG.get(rlKey) || '0', 10);
  if (used >= 6) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rlKey, String(used + 1), { expirationTtl: 7200 });

  const ts = Date.now();
  const id = String(ts).padStart(15, '0') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = { id, ts, name, type, gov, contact, email, bio, consent, ip: ip.slice(0, 45) };
  await env.REG.put('reg:' + id, JSON.stringify(rec));
  return j({ ok: true, id });
}
