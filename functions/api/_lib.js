export const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-headers': 'content-type,x-admin-key',
  'access-control-allow-methods': 'GET,POST,DELETE,OPTIONS',
  'access-control-max-age': '86400'
};
export function j(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...CORS }
  });
}
export function preflight(req) {
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
  return null;
}
export async function sha256hex(s) {
  const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(h)].map(x => x.toString(16).padStart(2, '0')).join('');
}
export async function isAdmin(req, env) {
  const k = (req.headers.get('x-admin-key') || '').trim();
  if (!k) return false;
  const stored = await env.REG.get('config:admin_hash');
  if (!stored) return false;
  return (await sha256hex(k)) === stored;
}
// Venue ids used by the site pages. The API once accepted a short id for Rod El Farag;
// both spellings normalise to the canonical page id so stored data and pages agree.
export const PLACE_ID = { helmeya: 'helmeya', rodelfarag: 'rawd-elfarag', 'rawd-elfarag': 'rawd-elfarag' };
export function placeId(v) {
  return PLACE_ID[String(v == null ? '' : v).trim().slice(0, 20)] || '';
}
export function clean(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
}
