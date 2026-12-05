// Site-wide like counters: one KV key per page (plike:<key>). No accounts: the browser remembers its
// own like in localStorage, the counter lives in KV. One KV write per tap; reads are the cheap side.
import { j, preflight } from './_lib.js';

const KEY_RE = /^[a-z0-9][a-z0-9/_.-]{2,90}$/;

function count(v) {
  const n = parseInt(v || '0', 10);
  return Number.isFinite(n) && n > 0 ? n : 0;
}

function normKey(v) {
  const raw = String(v == null ? '' : v).trim().toLowerCase();
  if (raw.startsWith('player:')) {
    const id = raw.slice(7);
    return /^[a-z0-9-]{6,40}$/.test(id) ? 'player:' + id : '';
  }
  const k = raw.replace(/^\/+/, '');
  return KEY_RE.test(k) ? k : '';
}

// A like only counts for a page that really exists, so a script cannot fill KV with junk keys.
async function targetExists(k, request, env) {
  if (k.startsWith('player:')) return !!(await env.REG.get('pub:' + k.slice(7)));
  try {
    const r = await env.ASSETS.fetch(new URL('/' + k, request.url));
    return r.ok;
  } catch (e) {
    return false;
  }
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const u = new URL(request.url);
  const k = normKey(u.searchParams.get('k') || u.searchParams.get('id'));
  if (!k) return j({ ok: false, error: 'k' }, 400);
  return j({ ok: true, k, likes: count(await env.REG.get('plike:' + k)) });
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  let b; try { b = await request.json(); } catch (e) { return j({ ok: false, error: 'bad' }, 400); }
  const k = normKey(b.k || b.id);
  if (!k) return j({ ok: false, error: 'k' }, 400);
  if (!(await targetExists(k, request, env))) return j({ ok: false, error: 'notfound' }, 404);
  const cur = count(await env.REG.get('plike:' + k));
  const next = Math.max(0, cur + (b.on ? 1 : -1));
  await env.REG.put('plike:' + k, String(next));
  return j({ ok: true, k, likes: next });
}
