// Admin: review a player's pending self-edit. Nothing is live until it is approved here.
// Approve applies the stored fields (and any photo) and writes a revertable entry to the change log.
import { j, preflight, isAdmin, clean } from '../_lib.js';
import { applyFields, diffProf, persist, loadRecord } from '../_edit.js';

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
    const r = await env.REG.list({ prefix: 'papp:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      let e; try { e = JSON.parse(v); } catch (x) { continue; }
      let play = null, prof = null;
      try { const pv = await env.REG.get('play:' + e.id); if (pv) play = JSON.parse(pv); } catch (x) {}
      try { const pf = await env.REG.get('prof:' + e.id); if (pf) prof = JSON.parse(pf); } catch (x) {}
      out.push({
        id: e.id, ts: e.ts, changes: e.changes || [], has_photo: !!e.photo,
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
  const action = clean(d.action, 10);
  if (!id || !['approve', 'reject'].includes(action)) return j({ ok: false, error: 'طلب غير صالح' }, 400);

  const raw = await env.REG.get('papp:' + id);
  if (!raw) return j({ ok: false, error: 'مفيش تعديل مستني بالرقم ده' }, 404);
  let e; try { e = JSON.parse(raw); } catch (x) { return j({ ok: false }, 400); }

  if (action === 'reject') {
    await env.REG.delete('papp:' + id);
    return j({ ok: true, id, state: 'rejected' });
  }

  const rec = await loadRecord(env, id);
  if (!rec) return j({ ok: false, error: 'مفيش تسجيل بالرقم ده' }, 404);
  const { play, prof } = rec;
  const prevProf = JSON.parse(JSON.stringify(prof));
  const prevPlay = JSON.parse(JSON.stringify(play));

  const a = applyFields(play, prof, e.fields || {});
  if (!a.ok) return j({ ok: false, error: a.error }, a.code || 400);

  if (e.photo) {
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(e.photo);
    if (!m) return j({ ok: false, error: 'الصورة غير صالحة' }, 400);
    await env.REG.put('photo:' + id, m[2], { metadata: { type: m[1] } });
    prof.photo = true; play.photo = true; prof.photo_pending = false;
  }

  await persist(env, play, prof);

  const changes = diffProf(prevProf, prof);
  if (changes.length) {
    const ts = Date.now();
    await env.REG.put('elog:' + id + ':' + ts, JSON.stringify({ id, ts, by: 'player', changes, prev: { prof: prevProf, play: prevPlay } }),
      { expirationTtl: 90 * 24 * 60 * 60 });
  }
  await env.REG.delete('papp:' + id);
  return j({ ok: true, id, state: 'approved', changes: changes.length, published: prof.status === 'approved' });
}
