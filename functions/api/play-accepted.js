// Public read: accepted "back to basketball" requests from the directory store (a: keys, status contacted).
// First name only + area + days + age in years. Never phone, email or family name.
// Accepted = status 'contacted' (the admin panel's accept action). A record with hidden:true, or one set back
// to 'new' or deleted in the panel, disappears from this list on the next request.
import { j, preflight } from './_lib.js';

function firstName(s) {
  const t = String(s || '').trim().split(/\s+/);
  return t[0] || '';
}

function strip(s) {
  return String(s || '')
    .replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '')
    .replace(/\+?\d[\d\s-]{6,}/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function ageYears(v) {
  const m = String(v == null ? '' : v).match(/\d{1,2}/);
  if (!m) return null;
  const n = Number(m[0]);
  return n > 0 && n < 100 ? n : null;
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request);
  if (p) return p;
  const DIR = env.DIR;
  if (!DIR) return j({ items: [], error: 'no_store' }, 503);
  const out = [];
  let cursor;
  do {
    const r = await DIR.list({ prefix: 'a:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await DIR.get(k.name);
      if (!v) continue;
      let o;
      try { o = JSON.parse(v); } catch (e) { continue; }
      if (!o || o.status !== 'contacted' || o.hidden === true) continue;
      if (o.request_type && o.request_type !== 'play') continue;
      out.push(o);
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => (b.ts || 0) - (a.ts || 0));
  const items = out.slice(0, 100).map(o => ({
    id: o.id,
    name: firstName(o.name),
    age_years: ageYears(o.age),
    area: strip(o.court_location),
    days: strip(o.days),
  }));
  return j({ items });
}
