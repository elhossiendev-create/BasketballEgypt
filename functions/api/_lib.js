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
// Weight is stored as one of six groups (the top one open-ended). Older records hold exact kilos
// or 'over120'; weightGroup() maps those to the matching group so old data still displays.
export const WEIGHT_GROUPS = ['lt60', '60-69', '70-79', '80-89', '90-99', '100+'];
export const WEIGHT_AR = {
  lt60: 'الوزن أقل من 60 كجم', '60-69': 'الوزن 60–69 كجم', '70-79': 'الوزن 70–79 كجم',
  '80-89': 'الوزن 80–89 كجم', '90-99': 'الوزن 90–99 كجم', '100+': 'الوزن 100 كجم فأكثر'
};
export function weightGroup(v) {
  const s = String(v == null ? '' : v).trim();
  if (WEIGHT_GROUPS.includes(s)) return s;
  if (s === 'over120') return '100+';
  if (!/^[0-9]{1,3}$/.test(s)) return '';
  const n = parseInt(s, 10);
  return n < 60 ? 'lt60' : n < 70 ? '60-69' : n < 80 ? '70-79' : n < 90 ? '80-89' : n < 100 ? '90-99' : '100+';
}
export function clean(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
}

// Age in whole years from a YYYY-MM-DD date of birth. Returns null when the date is not usable.
export function ageFromDob(dob) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(dob == null ? '' : dob).trim());
  if (!m) return null;
  const y = +m[1], mo = +m[2], d = +m[3];
  const probe = new Date(Date.UTC(y, mo - 1, d));
  if (probe.getUTCFullYear() !== y || probe.getUTCMonth() !== mo - 1 || probe.getUTCDate() !== d) return null;
  const now = new Date();
  let a = now.getUTCFullYear() - y;
  const bm = now.getUTCMonth() + 1, bd = now.getUTCDate();
  if (bm < mo || (bm === mo && bd < d)) a--;
  if (a < 4 || a > 100) return null;
  return a;
}
export function ageBand(n) {
  if (n == null) return '';
  return n < 18 ? 'under-18' : n < 25 ? '18-24' : n < 35 ? '25-34' : n < 45 ? '35-44' : '45+';
}
export const MINOR_AGE = 18;
