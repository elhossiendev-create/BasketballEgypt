import { j, preflight } from '../_lib.js';
export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const h = await env.REG.get('config:admin_hash');
  return j({ ok: true, configured: !!h });
}
