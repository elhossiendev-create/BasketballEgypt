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
  out.sort((a, b) => b.ts - a.ts);
  return j({ ok: true, count: out.length, rows: out });
}
