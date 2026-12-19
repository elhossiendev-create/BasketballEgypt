import { j, preflight, isAdmin } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}


export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const out = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'reg:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (v) { try { out.push(JSON.parse(v)); } catch (e) {} }
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  // Academy / play requests live under a: (imported archive keys) and acad: (new ones);
  // profiles under prof:. One response, typed, so the admin page needs no second endpoint.
  for (const prefix of ['acad:', 'a:']) {
    let cur;
    do {
      const r = await env.REG.list({ prefix, limit: 1000, cursor: cur });
      for (const k of r.keys) {
        const v = await env.REG.get(k.name);
        if (!v) continue;
        try {
          const rec = JSON.parse(v);
          if (!rec.id) rec.id = k.name.slice(prefix.length);
          rec.key = k.name;
          rec.kind = 'academy';
          out.push(rec);
        } catch (e) {}
      }
      cur = r.list_complete ? null : r.cursor;
    } while (cur);
  }
  let pc;
  do {
    const r = await env.REG.list({ prefix: 'prof:', limit: 1000, cursor: pc });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      try {
        const rec = JSON.parse(v);
        rec.key = k.name;
        rec.kind = rec.kind || 'profile';
        out.push(rec);
      } catch (e) {}
    }
    pc = r.list_complete ? null : r.cursor;
  } while (pc);
  out.sort((a, b) => (b.ts || 0) - (a.ts || 0));
  const academy = out.filter((r) => r.kind === 'academy');
  return j({ ok: true, count: out.length, academyCount: academy.length, rows: out, items: academy });
}
