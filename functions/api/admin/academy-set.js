import { j, preflight, isAdmin, clean } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false }, 400); }
  const id = clean(d.id, 60);
  const action = clean(d.action, 20);
  if (!/^[0-9]{15}-[a-z0-9]{4,10}$/.test(id)) return j({ ok: false, error: 'معرّف غير صحيح' }, 400);
  const key = 'acad:' + id;
  const raw = await env.REG.get(key);
  if (!raw) return j({ ok: false, error: 'الطلب مش موجود' }, 404);
  if (action === 'delete') {
    await env.REG.delete(key);
    return j({ ok: true, deleted: true });
  }
  if (action === 'contacted') {
    let rec = {};
    try { rec = JSON.parse(raw); } catch (e) {}
    rec.status = 'contacted';
    rec.contactedAt = Date.now();
    await env.REG.put(key, JSON.stringify(rec));
    return j({ ok: true, status: 'contacted' });
  }
  return j({ ok: false, error: 'إجراء غير معروف' }, 400);
}
