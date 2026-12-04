import { j, preflight, isAdmin, CORS } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}


export async function onRequestGet({ request, env }) {
  const p = request.method === 'OPTIONS' ? new Response(null, { status: 204, headers: CORS }) : null;
  if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const rows = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'reg:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (v) { try { rows.push(JSON.parse(v)); } catch (e) {} }
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  rows.sort((a, b) => b.ts - a.ts);
  const q = s => '"' + String(s == null ? '' : s).replace(/"/g, '""') + '"';
  const head = ['التاريخ','الاسم','النوع','المحافظة','رقم التواصل','البريد','نبذة','الموافقة'];
  const lines = [head.map(q).join(',')];
  for (const r of rows) {
    const dt = new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Africa/Cairo' });
    lines.push([dt, r.name, r.type, r.gov, r.contact, r.email, r.bio, r.consent ? 'نعم' : 'لا'].map(q).join(','));
  }
  return new Response('\ufeff' + lines.join('\r\n'), {
    headers: {
      'content-type': 'text/csv; charset=utf-8',
      'content-disposition': 'attachment; filename="registrations-' + new Date().toISOString().slice(0, 10) + '.csv"',
      'cache-control': 'no-store', ...CORS
    }
  });
}
