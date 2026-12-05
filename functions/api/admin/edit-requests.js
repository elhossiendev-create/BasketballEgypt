// Admin: list the players who asked to edit their own profile, and activate or reject each request.
import { j, preflight, isAdmin, clean } from '../_lib.js';

const PLACE_AR = { helmeya: 'مركز شباب الحلمية', 'rawd-elfarag': 'مركز شباب روض الفرج', rodelfarag: 'مركز شباب روض الفرج' };

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const out = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'ereq:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      let q; try { q = JSON.parse(v); } catch (e) { continue; }
      let play = null, prof = null;
      try { const pv = await env.REG.get('play:' + q.id); if (pv) play = JSON.parse(pv); } catch (e) {}
      try { const pf = await env.REG.get('prof:' + q.id); if (pf) prof = JSON.parse(pf); } catch (e) {}
      out.push({
        id: q.id, ts: q.ts, active: q.active === true && (q.expires || 0) > Date.now(),
        expires: q.expires || 0,
        name: (prof && prof.nick ? prof.nick : (play ? String(play.name || '').split(/\s+/)[0] : '')) +
              (prof && prof.surname ? ' ' + prof.surname : ''),
        phone: play ? play.phone : '', place: PLACE_AR[(prof && prof.place) || (play && play.place)] || ''
      });
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => b.ts - a.ts);
  return j({ ok: true, count: out.length, rows: out });
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const id = clean(d.id, 40);
  const action = clean(d.action, 12);
  if (!id || !['activate', 'reject'].includes(action)) return j({ ok: false, error: 'طلب غير صالح' }, 400);
  const raw = await env.REG.get('ereq:' + id);
  if (!raw) return j({ ok: false, error: 'مفيش طلب بالرقم ده' }, 404);
  let q; try { q = JSON.parse(raw); } catch (e) { return j({ ok: false }, 400); }
  if (action === 'reject') {
    await env.REG.delete('ereq:' + id);
    return j({ ok: true, id, state: 'rejected' });
  }
  q.active = true;
  q.expires = Date.now() + 45 * 60 * 1000;
  await env.REG.put('ereq:' + id, JSON.stringify(q), { expirationTtl: 60 * 60 * 24 * 7 });
  return j({ ok: true, id, state: 'active', expires: q.expires });
}
