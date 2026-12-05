// Player asks to edit his own profile. Knowing the mobile number alone changes nothing:
// the page issues a one-time code and the request stays inactive until the section admin
// activates it from the panel. Then the code opens a 45-minute window to edit.
import { j, preflight, clean, sha256hex } from './_lib.js';
import { loadRecord } from './_edit.js';

const PLACE_AR = { helmeya: 'مركز شباب الحلمية', 'rawd-elfarag': 'مركز شباب روض الفرج', rodelfarag: 'مركز شباب روض الفرج' };

async function findId(env, phone) {
  const digits = String(phone || '').replace(/[^0-9]/g, '');
  if (digits.length < 8) return '';
  return (await env.REG.get('byphone:' + (await sha256hex(digits)))) || '';
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const url = new URL(request.url);
  const phone = clean(url.searchParams.get('phone'), 20);
  const id = await findId(env, phone);
  if (!id) return j({ ok: false, error: 'الرقم ده مش مسجل عندنا' }, 404);
  const raw = await env.REG.get('ereq:' + id);
  if (!raw) return j({ ok: true, active: false, state: 'none' });
  let r; try { r = JSON.parse(raw); } catch (e) { return j({ ok: true, active: false, state: 'none' }); }
  const active = r.active === true && (r.expires || 0) > Date.now();
  const out = { ok: true, active, state: active ? 'active' : 'pending', expires: r.expires || 0 };
  if (active) {
    const rec = await loadRecord(env, id);
    if (rec) {
      const p2 = rec.prof;
      out.fields = {
        nick: p2.nick || '', surname: p2.surname || '', place: p2.place || '',
        venues: Array.isArray(p2.venues) ? p2.venues : [], level: p2.level || '',
        position: p2.position || 'any', years: p2.years || '', days: p2.days || '',
        looking_for: p2.looking_for || '', height: p2.height || '', weight: p2.weight || '',
        clubs: p2.clubs || '', photo: !!p2.photo, photo_pending: !!p2.photo_pending
      };
    }
  }
  return j(out);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const phone = clean(d.phone, 20);
  if (!/^[0-9+\-\s()]{8,20}$/.test(phone)) return j({ ok: false, error: 'اكتب رقم الموبايل اللي سجلت بيه' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rl = 'rle:' + ip + ':' + hour;
  const used = parseInt(await env.REG.get(rl) || '0', 10);
  if (used >= 5) return j({ ok: false, error: 'محاولات كتير، جرّب بعد ساعة' }, 429);
  await env.REG.put(rl, String(used + 1), { expirationTtl: 7200 });

  const id = await findId(env, phone);
  if (!id) return j({ ok: false, error: 'الرقم ده مش مسجل عندنا. سجّل الأول من صفحة «سجّل للعب».' }, 404);
  const rec = await loadRecord(env, id);
  if (!rec) return j({ ok: false, error: 'مفيش تسجيل بالرقم ده' }, 404);

  const code = String(Math.floor(100000 + Math.random() * 900000));
  const req = { id, code_hash: await sha256hex(code), ts: Date.now(), active: true, expires: Date.now() + 45 * 60 * 1000, tries: 0 };
  await env.REG.put('ereq:' + id, JSON.stringify(req), { expirationTtl: 60 * 60 * 24 * 7 });

  return j({
    ok: true, code, id, active: true, expires: req.expires,
    name: (rec.prof.nick || '') + (rec.prof.surname ? ' ' + rec.prof.surname : ''),
    place: PLACE_AR[rec.prof.place] || ''
  });
}
