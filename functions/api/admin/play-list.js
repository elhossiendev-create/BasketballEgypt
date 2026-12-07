import { j, preflight, isAdmin, weightGroup, WEIGHT_AR } from '../_lib.js';

const PLACE_AR = { helmeya: 'مركز شباب الحلمية', 'rawd-elfarag': 'مركز شباب روض الفرج', rodelfarag: 'مركز شباب روض الفرج' };
const LEVEL_AR = { white: 'أبيض', beginner: 'مبتدئ', intermediate: 'متوسط', advanced: 'متقدم', world: 'عالمي' };
const AGE_AR = { 'under-18': 'تحت 18', '18-24': 'من 18 إلى 24', '25-34': 'من 25 إلى 34', '35-44': 'من 35 إلى 44', '45+': 'كبار السن +45' };

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const out = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'play:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (v) { try { out.push(JSON.parse(v)); } catch (e) {} }
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  out.sort((a, b) => b.ts - a.ts);
  const rows = [];
  for (const r of out) {
    let prof = null;
    try { const pv = await env.REG.get('prof:' + r.id); if (pv) prof = JSON.parse(pv); } catch (e) {}
    rows.push({
      ...r,
      place_ar: PLACE_AR[r.place] || r.place,
      age_ar: AGE_AR[r.age] || r.age,
      level_ar: LEVEL_AR[r.level] || r.level,
      nick: prof ? prof.nick : '',
      surname: prof ? (prof.surname || '') : (r.surname || ''),
      profile_status: prof ? prof.status : '',
      dob: (prof && prof.dob) || r.dob || '',
      age_years: (prof && prof.age_years != null) ? prof.age_years : (r.age_years == null ? null : r.age_years),
      minor: (prof && prof.minor === true) || r.minor === true,
      guardian_ok: prof ? prof.guardian_ok === true : false,
      note_ok: (prof && prof.note_ok === true) || r.note_ok === true,
      profile_photo: prof ? !!prof.photo : false,
      photo_pending: prof ? !!prof.photo_pending : false,
      height: prof ? (prof.height || '') : '',
      weight: prof ? (prof.weight || '') : '',
      weight_ar: prof ? (WEIGHT_AR[weightGroup(prof.weight)] || '') : '',
      clubs: prof ? (prof.clubs || '') : '',
      venues: (prof && Array.isArray(prof.venues) ? prof.venues : []).map(v => PLACE_AR[v]).filter(Boolean)
    });
  }
  return j({ ok: true, count: rows.length, rows });
}
