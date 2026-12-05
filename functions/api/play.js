// Public endpoint: sign-up to play at a listed place (get-back-into-basketball page).
// Stores one KV record per sign-up under play:<id>. Free Cloudflare Pages Function, same REG namespace as /api/register.
import { j, preflight, clean } from '../_lib.js';

const PLACES = ['helmeya', 'rodelfarag'];
const AGES = ['18-24', '25-34', '35-44', '45+'];
const LEVELS = ['beginner', 'intermediate', 'advanced'];

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }

  const place = clean(d.place, 20);
  const name = clean(d.name, 60);
  const phone = clean(d.phone, 20);
  const age = clean(d.age, 10);
  const level = clean(d.level, 20);
  const note = clean(d.note, 300);
  const consent = d.consent === true;

  if (!PLACES.includes(place)) return j({ ok: false, error: 'اختار المكان' }, 400);
  if (name.length < 3) return j({ ok: false, error: 'الاسم مطلوب (3 حروف على الأقل)' }, 400);
  if (!/^[0-9+\-\s()]{8,20}$/.test(phone)) return j({ ok: false, error: 'رقم الموبايل غير صحيح' }, 400);
  if (!AGES.includes(age)) return j({ ok: false, error: 'اختار الفئة العمرية' }, 400);
  if (!LEVELS.includes(level)) return j({ ok: false, error: 'اختار المستوى' }, 400);
  if (!consent) return j({ ok: false, error: 'لازم توافق على حفظ البيانات' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rlKey = 'rlp:' + ip + ':' + hour;
  const used = parseInt(await env.REG.get(rlKey) || '0', 10);
  if (used >= 6) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rlKey, String(used + 1), { expirationTtl: 7200 });

  const ts = Date.now();
  const id = String(ts).padStart(15, '0') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = { id, ts, place, name, phone, age, level, note, consent, ip: ip.slice(0, 45) };
  await env.REG.put('play:' + id, JSON.stringify(rec));
  return j({ ok: true, id });
}
