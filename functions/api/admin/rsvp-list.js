// Admin: this week's RSVP per venue — counts plus who answered (name and mobile for admin only).
import { j, preflight, isAdmin } from '../_lib.js';

const PLACES = { helmeya: { day: 5, ar: 'مركز شباب الحلمية', dayAr: 'الجمعة' }, 'rawd-elfarag': { day: 4, ar: 'مركز شباب روض الفرج', dayAr: 'الخميس' } };

function cairoToday() {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
}
function weekKey(place) {
  const p = PLACES[place];
  const d = new Date(cairoToday() + 'T12:00:00Z');
  const delta = (p.day - d.getUTCDay() + 7) % 7;
  d.setUTCDate(d.getUTCDate() + delta);
  return d.toISOString().slice(0, 10);
}

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const out = {};
  for (const place of Object.keys(PLACES)) {
    const wk = weekKey(place);
    const rows = [];
    let cursor;
    do {
      const r = await env.REG.list({ prefix: 'rsvp:' + place + ':' + wk + ':', limit: 1000, cursor });
      for (const k of r.keys) {
        const v = await env.REG.get(k.name);
        if (!v) continue;
        let rec; try { rec = JSON.parse(v); } catch (e) { continue; }
        let who = null;
        const pv = await env.REG.get('play:' + rec.play_id);
        if (pv) { try { const pr = JSON.parse(pv); who = { name: pr.name, phone: pr.phone }; } catch (e) {} }
        rows.push({ play_id: rec.play_id, answer: rec.answer, ts: rec.ts, name: who ? who.name : '', phone: who ? who.phone : '' });
      }
      cursor = r.list_complete ? null : r.cursor;
    } while (cursor);
    rows.sort((a, b) => b.ts - a.ts);
    out[place] = {
      place_ar: PLACES[place].ar,
      day_ar: PLACES[place].dayAr,
      week: wk,
      yes: rows.filter(r => r.answer === 'yes').length,
      no: rows.filter(r => r.answer === 'no').length,
      rows
    };
  }
  return j({ ok: true, places: out });
}
