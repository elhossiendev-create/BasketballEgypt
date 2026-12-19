import { j, preflight, isAdmin } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const items = [];
  const seen = new Set();
  for (const prefix of ['acad:', 'a:']) {
    let cursor;
    do {
      const r = await env.REG.list({ prefix, limit: 1000, cursor });
      for (const k of r.keys) {
        if (seen.has(k.name)) continue;
        seen.add(k.name);
        const v = await env.REG.get(k.name);
        if (!v) continue;
        try {
          const rec = JSON.parse(v);
          if (!rec.id) rec.id = k.name.slice(prefix.length);
          rec.key = k.name;
          items.push(rec);
        } catch (e) {}
      }
      cursor = r.list_complete ? null : r.cursor;
    } while (cursor);
  }
  items.sort((a, b) => (b.ts || 0) - (a.ts || 0));
  return j({ ok: true, count: items.length, items });
}
