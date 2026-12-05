import { j, preflight } from '../_lib.js';

// Browsers preflight this call because the page sends x-admin-key: without an OPTIONS handler
// Cloudflare answers 405 and the admin page reports a connection error instead of reading KV.
export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const h = await env.REG.get('config:admin_hash');
  return j({ ok: true, configured: !!h });
}
