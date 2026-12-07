// Shared edit logic for one play registration + its profile card.
// Used by the admin edit endpoint and by the player's own edit endpoint (after code verification).
// Writes play:<id>, prof:<id>, and keeps pub:<id> in step so a published card changes on the next load.
import { clean, placeId, weightGroup } from './_lib.js';

export const VENUES = ['helmeya', 'rawd-elfarag'];
export const LEVELS = ['white', 'beginner', 'intermediate', 'advanced', 'world'];
export const POSITIONS = ['any', '1', '2', '3', '4', '5'];
export const LOOKING = ['', 'group', 'friendly', 'training', 'zero'];
export const STATUSES = ['approved', 'pending', 'hidden'];

// The note is only published for a record whose owner agreed to it (the new consent text),
// or for the section owner's own profile.
export const NOTE_OWNER = '001796478298608-8i5u4z';
export function noteAllowed(prof) {
  return !!prof && (prof.id === NOTE_OWNER || prof.note_ok === true);
}

export function card(prof) {
  return {
    id: prof.id, ts: prof.ts, nick: prof.nick, place: prof.place, level: prof.level,
    gender: prof.gender || '', age_years: prof.age_years == null ? null : prof.age_years,
    gov: prof.gov || '', city: prof.city || '', areas: Array.isArray(prof.areas) ? prof.areas : [],
    opportunity: prof.opportunity || prof.looking_for || '',
    skills: prof.skills && typeof prof.skills === 'object' ? prof.skills : null,
    prev_clubs: Array.isArray(prof.prev_clubs) ? prof.prev_clubs : [],
    weight_kg: prof.weight_kg || '',
    position: prof.position, years: prof.years, days: prof.days, looking_for: prof.looking_for,
    height: prof.height || '', weight: prof.weight || '', clubs: prof.clubs || '',
    age_years: prof.age_years == null ? null : prof.age_years,
    venues: Array.isArray(prof.venues) ? prof.venues : [],
    note: noteAllowed(prof) ? (prof.note || '') : '',
    photo: !!prof.photo
  };
}

// Applies only the fields present in d. Returns {ok:false, error, code} on a validation failure.
export function applyFields(play, prof, d) {
  const has = k => Object.prototype.hasOwnProperty.call(d, k);

  if (has('nick')) {
    const nick = clean(d.nick, 30);
    if (nick.length < 2) return { ok: false, error: 'الاسم الأول قصير', code: 400 };
    prof.nick = nick;
  }
  if (has('surname')) {
    const surname = clean(d.surname, 20);
    prof.surname = surname; play.surname = surname;
  }
  if (has('place')) {
    const place = placeId(d.place);
    if (!place) return { ok: false, error: 'اختار المكان', code: 400 };
    prof.place = place; play.place = place;
  }
  if (has('venues')) {
    const vin = Array.isArray(d.venues) ? d.venues : [];
    const venues = VENUES.filter(v => vin.includes(v));
    prof.venues = venues; play.venues = venues;
  }
  if (has('level')) {
    if (!LEVELS.includes(d.level)) return { ok: false, error: 'المستوى غير صحيح', code: 400 };
    prof.level = d.level; play.level = d.level;
  }
  if (has('position')) {
    if (!POSITIONS.includes(d.position)) return { ok: false, error: 'المركز غير صحيح', code: 400 };
    prof.position = d.position; play.position = d.position;
  }
  if (has('years')) { const v = clean(d.years, 30); prof.years = v; play.years = v; }
  if (has('days')) { const v = clean(d.days, 60); prof.days = v; play.days = v; }
  if (has('looking_for')) {
    if (!LOOKING.includes(d.looking_for)) return { ok: false, error: 'قيمة غير صحيحة', code: 400 };
    prof.looking_for = d.looking_for; play.looking_for = d.looking_for;
  }
  if (has('height')) {
    const h = clean(d.height, 3);
    if (h && (!/^[0-9]{2,3}$/.test(h) || +h < 120 || +h > 220)) return { ok: false, error: 'الطول لازم يكون بين 120 و220 سم', code: 400 };
    prof.height = h; play.height = h;
  }
  if (has('weight')) {
    const raw = clean(d.weight, 8);
    const w = raw === '' ? '' : weightGroup(raw);
    if (raw !== '' && !w) return { ok: false, error: 'اختار الوزن من القائمة', code: 400 };
    prof.weight = w; play.weight = w;
  }
  if (has('clubs')) { const v = clean(d.clubs, 80); prof.clubs = v; play.clubs = v; }
  if (has('note')) play.note = clean(d.note, 300);
  return { ok: true };
}

// Photo handling needs KV, so it stays async. photoKey decides whether it goes live at once (admin)
// or waits for review (a player's own upload -> photonew:<id> until an admin approves it).
export async function applyPhoto(env, play, prof, d, { review }) {
  const id = prof.id;
  if (d.removePhoto === true) {
    await env.REG.delete('photo:' + id);
    await env.REG.delete('photonew:' + id);
    prof.photo = false; play.photo = false; prof.photo_pending = false;
  } else if (typeof d.photo === 'string' && d.photo) {
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(d.photo);
    if (!m) return { ok: false, error: 'الصورة غير صالحة', code: 400 };
    if (m[2].length > 400000) return { ok: false, error: 'الصورة كبيرة', code: 400 };
    if (review) {
      await env.REG.put('photonew:' + id, m[2], { metadata: { type: m[1] } });
      prof.photo_pending = true;
    } else {
      await env.REG.put('photo:' + id, m[2], { metadata: { type: m[1] } });
      prof.photo = true; play.photo = true; prof.photo_pending = false;
    }
  }
  if (Object.prototype.hasOwnProperty.call(d, 'consentPhoto')) {
    play.consent_photo = d.consentPhoto === true;
    if (d.consentPhoto !== true) {
      await env.REG.delete('photo:' + id);
      await env.REG.delete('photonew:' + id);
      prof.photo = false; play.photo = false; prof.photo_pending = false;
    }
  }
  return { ok: true };
}

// Move a pending photo into place (admin approval).
export async function approvePendingPhoto(env, prof, play) {
  const id = prof.id;
  const data = await env.REG.get('photonew:' + id);
  if (!data) return { ok: false, error: 'مفيش صورة مستنية موافقة', code: 404 };
  await env.REG.put('photo:' + id, data);
  await env.REG.delete('photonew:' + id);
  prof.photo = true; prof.photo_pending = false;
  if (play) play.photo = true;
  return { ok: true };
}

// A record under 18 is only published once a guardian's consent is recorded (owner decision 7 Dec 2026).
export function guardianBlocked(prof) {
  return !!prof && prof.minor === true && prof.guardian_ok !== true;
}

export async function persist(env, play, prof) {
  play.nick = prof.nick;
  if (prof.note_ok === true) play.note_ok = true; else delete play.note_ok;
  play.updated_at = new Date().toISOString();
  if (guardianBlocked(prof) && prof.status === 'approved') prof.status = 'pending';
  await env.REG.put('play:' + prof.id, JSON.stringify(play));
  await env.REG.put('prof:' + prof.id, JSON.stringify(prof));
  if (prof.status === 'approved' && !guardianBlocked(prof)) await env.REG.put('pub:' + prof.id, JSON.stringify(card(prof)));
  else await env.REG.delete('pub:' + prof.id);
}

export async function loadRecord(env, id) {
  const rawPlay = await env.REG.get('play:' + id);
  if (!rawPlay) return null;
  let play; try { play = JSON.parse(rawPlay); } catch (e) { return null; }
  const rawProf = await env.REG.get('prof:' + id);
  let prof = null;
  if (rawProf) { try { prof = JSON.parse(rawProf); } catch (e) {} }
  if (!prof) {
    const n0 = String(play.name || '').trim();
    prof = {
      id, ts: play.ts, nick: n0.split(/\s+/)[0].slice(0, 30), surname: play.surname || '',
      place: play.place, level: play.level, position: play.position || 'any',
      years: play.years || '', days: play.days || '', looking_for: play.looking_for || '',
      height: play.height || '', weight: play.weight || '', clubs: play.clubs || '',
      venues: Array.isArray(play.venues) ? play.venues : [], photo: !!play.photo,
      status: 'pending', consent_at: new Date().toISOString()
    };
  }
  return { play, prof };
}

const CARD_FIELDS = ['nick', 'surname', 'place', 'level', 'position', 'years', 'days', 'looking_for', 'height', 'weight', 'clubs'];
export function diffProf(a, b) {
  const out = [];
  for (const f of CARD_FIELDS) {
    const x = a[f] == null ? '' : a[f], y = b[f] == null ? '' : b[f];
    if (JSON.stringify(x) !== JSON.stringify(y)) out.push({ f, from: x, to: y });
  }
  if (JSON.stringify(a.venues || []) !== JSON.stringify(b.venues || [])) out.push({ f: 'venues', from: a.venues || [], to: b.venues || [] });
  if (!!a.photo !== !!b.photo) out.push({ f: 'photo', from: !!a.photo, to: !!b.photo });
  if (a.status !== b.status) out.push({ f: 'status', from: a.status, to: b.status });
  return out;
}
