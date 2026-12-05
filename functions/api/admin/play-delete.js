import { j, preflight, isAdmin, clean, sha256hex } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false }, 400); }
  const id = clean(d.id, 40);
  if (!id) return j({ ok: false }, 400);
  // also drop the phone index this sign-up created, so a deleted test number cannot answer RSVP
  const raw = await env.REG.get('play:' + id);
  if (raw) {
    try {
      const digits = String(JSON.parse(raw).phone || '').replace(/[^0-9]/g, '');
      if (digits.length >= 8) {
        const idx = 'byphone:' + (await sha256hex(digits));
        if ((await env.REG.get(idx)) === id) await env.REG.delete(idx);
      }
    } catch (e) {}
  }
  await env.REG.delete('play:' + id);
  await env.REG.delete('prof:' + id);
  await env.REG.delete('photo:' + id);
  await env.REG.delete('pub:' + id);
  return j({ ok: true });
}
