// Admin: the log of players editing their own profile, with the record as it was before each edit.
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
    const r = await env.REG.list({ prefix: 'elog:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      let e; try { e = JSON.parse(v); } catch (x) { continue; }
      let play = null, prof = null;
      try { const pv = await env.REG.get('play:' + e.id); if (pv) play = JSON.parse(pv); } catch (x) {}
      try { const pf = await env.REG.get('prof:' + e.id); if (pf) prof = JSON.parse(pf); } catch (x) {}
      out.push({
        key: k.name, id: e.id, ts: e.ts, by: e.by || 'player', changes: e.changes || [],
        name: (prof && prof.nick ? prof.nick : (play ? String(play.name || '').split(/\s+/)[0] : '')) +
              (prof && prof.surname ? ' ' + prof.surname : ''),
        phone: play ? play.phone : '', place: PLACE_AR[(prof && prof.place) || (play && play.place)] || ''
      });
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => b.ts - a.ts);
  return j({ ok: true, count: out.length, rows: out.slice(0, 200) });
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const key = clean(d.key, 80);
  if (!key || !key.startsWith('elog:')) return j({ ok: false, error: 'طلب غير صالح' }, 400);
  const raw = await env.REG.get(key);
  if (!raw) return j({ ok: false, error: 'مفيش تعديل بالرقم ده' }, 404);
  let e; try { e = JSON.parse(raw); } catch (x) { return j({ ok: false }, 400); }
  if (!e.prev || !e.prev.prof) return j({ ok: false, error: 'مفيش نسخة قديمة محفوظة' }, 400);

  const prof = e.prev.prof, play = e.prev.play || {};
  await env.REG.put('prof:' + e.id, JSON.stringify(prof));
  await env.REG.put('play:' + e.id, JSON.stringify(play));
  if (prof.status === 'approved') {
    await env.REG.put('pub:' + e.id, JSON.stringify({
      id: prof.id, ts: prof.ts, nick: prof.nick, surname: prof.surname || '', place: prof.place, level: prof.level,
      position: prof.position, years: prof.years, days: prof.days, looking_for: prof.looking_for,
      height: prof.height || '', weight: prof.weight || '', clubs: prof.clubs || '',
      venues: Array.isArray(prof.venues) ? prof.venues : [], photo: !!prof.photo
    }));
  } else {
    await env.REG.delete('pub:' + e.id);
  }
  await env.REG.delete(key);
  return j({ ok: true, id: e.id, reverted: true });
}
