// Public read: approved player profiles only (pub:<id>, written by an admin approval). Never phones or ages (only a u18 flag so the card can say under 18).
import { j, preflight, placeId, weightGroup, WEIGHT_AR } from './_lib.js';
import { noteAllowed } from './_edit.js';

const PLACE_AR = { helmeya: 'مركز شباب الحلمية', 'rawd-elfarag': 'مركز شباب روض الفرج', rodelfarag: 'مركز شباب روض الفرج' };
const LEVEL_AR = { white: 'أبيض', beginner: 'مبتدئ', intermediate: 'متوسط', advanced: 'متقدم', world: 'عالمي' };
const POS_AR = { any: 'بلعب كله / أي مركز', '1': 'مركز 1', '2': 'مركز 2', '3': 'مركز 3', '4': 'مركز 4', '5': 'مركز 5' };
const LOOK_AR = { '': '', group: 'عايز مجموعة ألعب معاها', friendly: 'مباريات ودية', training: 'أرجع للتمرين', zero: 'أبدأ من الصفر' };

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  const url = new URL(request.url);
  const place = placeId(url.searchParams.get('place'));
  const out = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'pub:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (!v) continue;
      try {
        const o = JSON.parse(v);
        if (place && o.place !== place && !(Array.isArray(o.venues) && o.venues.includes(place))) continue;
        out.push(o);
      } catch (e) {}
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => b.ts - a.ts);
  const rows = out.slice(0, 200).map(o => ({
    id: o.id,
    nick: o.nick,
    // first name only: no family name, no phone, no email, no full date of birth (owner decision 7 Dec 2026)
    gender: o.gender || '',
    age_years: o.age_years == null ? null : o.age_years,
    gov: o.gov || '',
    city: o.city || '',
    areas: Array.isArray(o.areas) ? o.areas : [],
    opportunity: o.opportunity || o.looking_for || '',
    skills: o.skills && typeof o.skills === 'object' ? o.skills : null,
    prev_clubs: Array.isArray(o.prev_clubs) ? o.prev_clubs : [],
    weight_kg: o.weight_kg || '',
    place: PLACE_AR[o.place] || '',
    level: LEVEL_AR[o.level] || '',
    position: POS_AR[o.position] || '',
    years: o.years || '',
    days: o.days || '',
    looking_for: LOOK_AR[o.looking_for] || '',
    height: o.height ? ('الطول ' + o.height + ' سم') : '',
    weight: WEIGHT_AR[weightGroup(o.weight)] || '',
    clubs: o.clubs || '',
    note: o.note || '',
    venues: (Array.isArray(o.venues) ? o.venues : []).map(v => PLACE_AR[v]).filter(Boolean),
    photo: !!o.photo
  }));
  // like counters live in their own keys so a tap writes one small value, never the profile
  const lk = await Promise.all(rows.map(r => env.REG.get('plike:player:' + r.id).catch(() => null)));
  rows.forEach((r, i) => { r.likes = Math.max(0, parseInt(lk[i] || '0', 10) || 0); });
  // The note is personal text: it is published only when that record's owner agreed to the new consent
  // text (note_ok) or it is the section owner's own profile. Everything else is dropped here.
  const nb = await Promise.all(rows.map(r => env.REG.get('play:' + r.id).catch(() => null)));
  rows.forEach((r, i) => {
    r.note = '';
    if (!nb[i]) return;
    try { const p = JSON.parse(nb[i]); r.u18 = p.age === 'under-18'; if (noteAllowed(p)) r.note = p.note || ''; } catch (e) {}
  });
  return new Response(JSON.stringify({ ok: true, count: rows.length, rows }), {
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store, max-age=0', 'access-control-allow-origin': '*' }
  });
}
