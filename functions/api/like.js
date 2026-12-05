// Player profile likes: one counter per published player, stored in KV as likes:<id>.
// No accounts: the browser remembers its own like in localStorage, the counter lives in KV.
// One KV write per tap (like or unlike); reads are free of charge on the current free plan limits.
import { j, preflight } from './_lib.js';

function count(v) {
  const n = parseInt(v || '0', 10);
  return Number.isFinite(n) && n > 0 ? n : 0;
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const id = (new URL(request.url).searchParams.get('id') || '').slice(0, 40);
  if (!id) return j({ ok: false, error: 'id' }, 400);
  const likes = count(await env.REG.get('likes:' + id));
  return j({ ok: true, id, likes });
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  let b; try { b = await request.json(); } catch (e) { return j({ ok: false, error: 'bad' }, 400); }
  const id = String(b.id || '').slice(0, 40);
  if (!id) return j({ ok: false, error: 'id' }, 400);
  const pub = await env.REG.get('pub:' + id);
  if (!pub) return j({ ok: false, error: 'notfound' }, 404);
  const cur = count(await env.REG.get('likes:' + id));
  const next = Math.max(0, cur + (b.on ? 1 : -1));
  await env.REG.put('likes:' + id, String(next));
  return j({ ok: true, id, likes: next });
}
