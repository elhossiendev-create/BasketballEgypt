import { j, preflight, clean } from '../_lib.js';

// Academy / "back to basketball" requests. Stored in the same KV namespace as /api/register
// so the admin page reads one store (the form used to post to a second Worker's KV).
const LEVELS = ['beginner', 'intermediate', 'advanced', 'return'];
const GROUPS = ['men', 'women'];

function digitsOnly(v) {
  return String(v == null ? '' : v)
    .replace(/[\u0660-\u0669]/g, (c) => String(c.charCodeAt(0) - 1632))
    .replace(/[\u06f0-\u06f9]/g, (c) => String(c.charCodeAt(0) - 1776))
    .replace(/[^0-9]/g, '');
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }

  // honeypot: a real visitor never fills this field
  if (clean(d.website, 40)) return j({ ok: true, id: null });

  const name = clean(d.name, 80);
  const displayName = clean(d.display_name, 40);
  const phone = clean(d.phone, 20);
  const email = clean(d.email, 120);
  const age = digitsOnly(clean(d.age, 3));
  const level = clean(d.level, 20);
  const group = clean(d.group, 10);
  const days = clean(d.days, 200);
  const notes = clean(d.notes, 500);
  const place = clean(d.court_location, 140);
  const requestType = clean(d.request_type, 20) || 'play';
  const lang = clean(d.lang, 5) || 'ar';
  const consent = d.consentAdults === true;

  if (name.length < 2) return j({ ok: false, error: 'الاسم مطلوب' }, 400);
  const ph = digitsOnly(phone);
  if (ph.length < 8 || ph.length > 15) return j({ ok: false, error: 'رقم التليفون غير صحيح' }, 400);
  if (!/^[0-9]{1,2}$/.test(age)) return j({ ok: false, error: 'السن غير صحيح' }, 400);
  if (level && !LEVELS.includes(level)) return j({ ok: false, error: 'المستوى غير صحيح' }, 400);
  if (group && !GROUPS.includes(group)) return j({ ok: false, error: 'المجموعة غير صحيحة' }, 400);
  if (place.length < 3) return j({ ok: false, error: 'المنطقة مطلوبة' }, 400);
  if (email && !/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email)) return j({ ok: false, error: 'البريد غير صحيح' }, 400);
  if (!consent) return j({ ok: false, error: 'لازم الموافقة' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rlKey = 'rl:acad:' + ip + ':' + hour;
  const used = parseInt((await env.REG.get(rlKey)) || '0', 10);
  if (used >= 6) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rlKey, String(used + 1), { expirationTtl: 7200 });

  // one phone, one request: the same number cannot register twice
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'acad:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      try {
        const rec = JSON.parse(v);
        if (rec && digitsOnly(rec.phone) === ph) {
          return j({ ok: false, error: 'الرقم ده مسجل عندنا بالفعل. لو محتاج تعدّل بياناتك كلّمنا على واتساب الموقع.', duplicate: true }, 409);
        }
      } catch (e) {}
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);

  const ts = Date.now();
  const id = String(ts).padStart(15, '0') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = {
    id, ts, name, display_name: displayName, phone, email, age, level, group, days, notes,
    court_location: place, request_type: requestType, lang,
    consent, status: 'new', ip: ip.slice(0, 45)
  };
  await env.REG.put('acad:' + id, JSON.stringify(rec));
  return j({ ok: true, id });
}
