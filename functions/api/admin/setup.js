import { j, preflight, sha256hex, isAdmin, CORS } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}


export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false }, 400); }
  const key = String(d.key == null ? '' : d.key);
  if (key.length < 8) return j({ ok: false, error: 'المفتاح لازم 8 حروف على الأقل' }, 400);
  const existing = await env.REG.get('config:admin_hash');
  if (existing && !(await isAdmin(request, env))) {
    return j({ ok: false, error: 'المفتاح متظبط بالفعل. ادخل بالمفتاح الحالي لتغييره.' }, 403);
  }
  await env.REG.put('config:admin_hash', await sha256hex(key));
  return j({ ok: true, configured: true });
}
