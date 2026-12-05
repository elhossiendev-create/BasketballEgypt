// Weekly attendance RSVP per venue. A registered player answers for himself only, verified by the
// phone number he registered with (hashed index byphone:<sha256>). The number is never returned publicly;
// the public read returns counts only, and the week key resets automatically each week.
import { j, preflight, clean, sha256hex, placeId } from './_lib.js';

const PLACES = {
  helmeya: { day: 5, ar: 'الجمعة', en: 'Friday' },        // Friday
  'rawd-elfarag': { day: 4, ar: 'الخميس', en: 'Thursday' } // Thursday
};

function cairoNow() {
  const s = new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  return s; // YYYY-MM-DD
}
// date of the next occurrence of the venue day (today counts while it is still that day)
function weekKey(place) {
  const p = PLACES[place];
  const today = cairoNow();
  const d = new Date(today + 'T12:00:00Z');
  const delta = (p.day - d.getUTCDay() + 7) % 7;
  d.setUTCDate(d.getUTCDate() + delta);
  return d.toISOString().slice(0, 10);
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const url = new URL(request.url);
  const place = placeId(url.searchParams.get('place'));
  if (!PLACES[place]) return j({ ok: false, error: 'مكان غير معروف' }, 400);
  const wk = weekKey(place);
  let yes = 0, no = 0, cursor;
  do {
    const r = await env.REG.list({ prefix: 'rsvp:' + place + ':' + wk + ':', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      try { if (JSON.parse(v).answer === 'yes') yes++; else no++; } catch (e) {}
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  return new Response(JSON.stringify({ ok: true, place, week: wk, day_ar: PLACES[place].ar, day_en: PLACES[place].en, yes, no }), {
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store, max-age=0', 'access-control-allow-origin': '*' }
  });
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const place = placeId(d.place);
  const phone = clean(d.phone, 20);
  const answer = clean(d.answer, 4);
  if (!PLACES[place]) return j({ ok: false, error: 'مكان غير معروف' }, 400);
  if (!['yes', 'no'].includes(answer)) return j({ ok: false, error: 'اختار جاي أو مش جاي' }, 400);
  if (!/^[0-9+\-\s()]{8,20}$/.test(phone)) return j({ ok: false, error: 'اكتب رقم الموبايل اللي سجلت بيه' }, 400);

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rlKey = 'rlr:' + ip + ':' + hour;
  const used = parseInt(await env.REG.get(rlKey) || '0', 10);
  if (used >= 20) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rlKey, String(used + 1), { expirationTtl: 7200 });

  const digits = phone.replace(/[^0-9]/g, '');
  const pid = await env.REG.get('byphone:' + (await sha256hex(digits)));
  if (!pid) return j({ ok: false, error: 'الرقم ده مش مسجل عندنا. سجّل الأول من صفحة «سجّل للعب».' }, 404);

  const wk = weekKey(place);
  const rec = { play_id: pid, place, week: wk, answer, ts: Date.now() };
  await env.REG.put('rsvp:' + place + ':' + wk + ':' + pid, JSON.stringify(rec));
  return j({ ok: true, answer, week: wk });
}
