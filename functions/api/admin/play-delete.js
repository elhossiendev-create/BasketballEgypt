import { j, preflight, isAdmin, clean } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false }, 400); }
  const id = clean(d.id, 40);
  if (!id) return j({ ok: false }, 400);
  await env.REG.delete('play:' + id);
  await env.REG.delete('prof:' + id);
  await env.REG.delete('photo:' + id);
  await env.REG.delete('pub:' + id);
  return j({ ok: true });
}
