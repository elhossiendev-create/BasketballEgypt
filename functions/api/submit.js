import { j, preflight, clean } from './_lib.js';

// Venue / academy / opportunity submissions (was posted to the old Worker's KV).
// Stored in the same REG namespace the admin page reads.
export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  if (clean(d.website, 40)) return j({ ok: true, id: null });   // honeypot
  const name = clean(d.name, 80);
  const phone = clean(d.phone, 20);
  if (name.length < 2) return j({ ok: false, error: 'الاسم مطلوب' }, 400);
  if (!/[0-9]{8,15}/.test(phone.replace(/[^0-9]/g, ''))) return j({ ok: false, error: 'رقم التليفون غير صحيح' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rl = 'rl:sub:' + ip + ':' + hour;
  const used = parseInt((await env.REG.get(rl)) || '0', 10);
  if (used >= 6) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rl, String(used + 1), { expirationTtl: 7200 });

  const ts = Date.now();
  const id = String(ts).padStart(15, '0') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = Object.assign({}, d, { id, ts, type: clean(d.type, 30) || 'venue', ip: ip.slice(0, 45) });
  delete rec.website;
  await env.REG.put('sub:' + id, JSON.stringify(rec));
  return j({ ok: true, id });
}
