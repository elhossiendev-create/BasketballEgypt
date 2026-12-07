// Public endpoint: sign-up to play at a listed place (get-back-into-basketball section).
// Stores one KV record per sign-up under play:<id>. Optional profile goes to prof:<id> (pending review),
// the photo to photo:<id>, and only an admin-approved card is copied to pub:<id> (what /api/play-public serves).
// Free Cloudflare Pages Function, same REG namespace as /api/register.
import { j, preflight, clean, sha256hex, placeId, weightGroup, ageFromDob, ageBand, MINOR_AGE } from './_lib.js';

const VENUES = ['helmeya', 'rawd-elfarag'];   // places a player says they play at (optional, multi-select)
const AGES = ['under-18', '18-24', '25-34', '35-44', '45+'];
const LEVELS = ['white', 'beginner', 'intermediate', 'advanced', 'world'];
const POSITIONS = ['any', '1', '2', '3', '4', '5'];
const LOOKING = ['', 'group', 'friendly', 'training', 'zero'];
const OPPS = ['group', 'friendly', 'training', 'zero', 'team', 'academy'];
const GENDERS = ['male', 'female'];
const SKILLS = ['shooting', 'passing', 'dribbling', 'defense', 'rebounding', 'fitness', 'offball', 'teamplay'];
const SKILL_LEVELS = ['beginner', 'intermediate', 'advanced', 'excellent'];

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }

  const place = placeId(d.place);
  const name = clean(d.name, 60);
  const phone = clean(d.phone, 20);
  const age = clean(d.age, 10);
  const level = clean(d.level, 20);
  const note = clean(d.note, 300);
  const position = clean(d.position, 6) || 'any';
  const years = clean(d.years, 30);
  const days = clean(d.days, 60);
  const looking = clean(d.looking_for, 12);
  const heightRaw = clean(d.height, 3);
  const weightRaw = clean(d.weight, 8);
  const clubs = clean(d.clubs, 80);
  const surname = clean(d.surname, 20);
  const dob = clean(d.dob, 10);
  const ageYears = dob ? ageFromDob(dob) : null;
  const minorAck = d.minor_ack === true;
  const gender = clean(d.gender, 10);
  const gov = clean(d.gov, 40);
  const city = clean(d.city, 60);
  const opportunity = clean(d.opportunity || looking, 12);
  const areasIn = Array.isArray(d.areas) ? d.areas.map(x => clean(x, 40)).filter(Boolean).slice(0, 6) : [];
  const weightKgRaw = clean(d.weight_kg != null ? d.weight_kg : (d.weight || ''), 4);
  const prevIn = Array.isArray(d.prev_clubs) ? d.prev_clubs.slice(0, 5) : [];
  const venuesIn = Array.isArray(d.venues) ? d.venues : [];
  const venues = VENUES.filter(v => venuesIn.includes(v));
  const height = heightRaw === '' ? '' : String(parseInt(heightRaw, 10));
  const weight = weightGroup(weightKgRaw);
  const skills = (function (v) {
    if (!v || typeof v !== 'object') return null;
    const out = {};
    for (const k of SKILLS) if (SKILL_LEVELS.includes(v[k])) out[k] = v[k];
    return Object.keys(out).length ? out : null;
  })(d.skills);
  const prevClubs = prevIn.map(x => ({
    club: clean(x && x.club, 60), tournament: clean(x && x.tournament, 60), level: clean(x && x.level, 60)
  })).filter(x => x.club || x.tournament);
  const consent = d.consent === true;
  const cProfile = d.consentProfile === true;
  const cPhoto = d.consentPhoto === true;

  if (!place) return j({ ok: false, error: 'اختار المكان' }, 400);
  if (name.length < 3) return j({ ok: false, error: 'الاسم مطلوب (3 حروف على الأقل)' }, 400);
  if (!/^[0-9+\-\s()]{8,20}$/.test(phone)) return j({ ok: false, error: 'رقم الموبايل غير صحيح' }, 400);
  if (dob && ageYears === null) return j({ ok: false, error: 'تاريخ الميلاد غير صحيح (يوم/شهر/سنة)' }, 400);
  if (!ageYears && !AGES.includes(age)) return j({ ok: false, error: 'اختار الفئة العمرية' }, 400);
  if (ageYears !== null && ageYears < MINOR_AGE && !minorAck)
    return j({ ok: false, error: 'أقل من 18 سنة: لازم تأكد إنك جاي معاك ولي أمرك' }, 400);
  if (!LEVELS.includes(level)) return j({ ok: false, error: 'اختار المستوى' }, 400);
  if (!consent) return j({ ok: false, error: 'لازم توافق على حفظ البيانات' }, 400);
  // showing a profile in the section is part of registering (owner decision 5 Dec 2026)
  if (!cProfile) return j({ ok: false, error: 'لازم توافق على ظهور بروفايلك في القسم' }, 400);
  if (!POSITIONS.includes(position)) return j({ ok: false, error: 'المركز غير صحيح' }, 400);
  if (looking && !OPPS.includes(looking)) return j({ ok: false, error: 'قيمة غير صحيحة' }, 400);
  if (height && (!/^[0-9]{2,3}$/.test(height) || +height < 120 || +height > 220)) return j({ ok: false, error: 'الطول لازم يكون بين 120 و220 سم' }, 400);
  if (!GENDERS.includes(gender)) return j({ ok: false, error: 'اختار النوع (رجال/سيدات)' }, 400);
  if (!gov) return j({ ok: false, error: 'اختار المحافظة' }, 400);
  if (city.length < 2) return j({ ok: false, error: 'اكتب المدينة أو المنطقة' }, 400);
  if (!height) return j({ ok: false, error: 'الطول مطلوب' }, 400);
  if (!/^[0-9]{2,3}$/.test(weightKgRaw) || +weightKgRaw < 20 || +weightKgRaw > 200)
    return j({ ok: false, error: 'الوزن مطلوب بالكيلو بين 20 و200' }, 400);
  if (!OPPS.includes(opportunity)) return j({ ok: false, error: 'اختار نوع الفرصة المطلوبة' }, 400);
  if (!areasIn.length) return j({ ok: false, error: 'اختار منطقة واحدة على الأقل عايز تلعب فيها' }, 400);

  // Photo: optional, only with both consents, jpeg/png data URL, max ~400KB of base64.
  let photoB64 = '', photoType = '';
  if (d.photo && cProfile && cPhoto) {
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String(d.photo));
    if (!m) return j({ ok: false, error: 'الصورة غير صالحة' }, 400);
    if (m[2].length > 400000) return j({ ok: false, error: 'الصورة كبيرة' }, 400);
    photoType = m[1]; photoB64 = m[2];
  }

  const ip = request.headers.get('cf-connecting-ip') || '';
  const hour = new Date().toISOString().slice(0, 13);
  const rlKey = 'rlp:' + ip + ':' + hour;
  const used = parseInt(await env.REG.get(rlKey) || '0', 10);
  if (used >= 6) return j({ ok: false, error: 'محاولات كتير، جرّب بعد شوية' }, 429);
  await env.REG.put(rlKey, String(used + 1), { expirationTtl: 7200 });

  const ts = Date.now();
  const id = String(ts).padStart(15, '0') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = {
    id, ts, place, name, phone, dob, age_years: ageYears, minor: ageYears !== null && ageYears < MINOR_AGE,
    minor_ack: ageYears !== null && ageYears < MINOR_AGE ? minorAck : undefined,
    age: ageYears !== null ? ageBand(ageYears) : age, level, note, position, years, days, looking_for: looking,
    gender, gov, city, areas: areasIn, opportunity, weight_kg: weightKgRaw, skills, prev_clubs: prevClubs,
    consent, consent_profile: cProfile, consent_photo: cPhoto, photo: !!photoB64,
    height, weight, clubs, venues, surname,
    ip: ip.slice(0, 45)
  };
  // Duplicate guard (owner decision 7 Dec 2026): the same phone number, or the same name + date of
  // birth, updates the record that already exists instead of adding a second one.
  const digits = phone.replace(/[^0-9]/g, '');
  const phKey = digits.length >= 8 ? 'byphone:' + (await sha256hex(digits)) : '';
  const nameKey = dob ? 'byname:' + (await sha256hex(name.toLowerCase().replace(/\s+/g, ' ') + '|' + dob)) : '';
  let dupId = '';
  if (phKey) dupId = (await env.REG.get(phKey)) || '';
  if (!dupId && nameKey) dupId = (await env.REG.get(nameKey)) || '';
  if (dupId) {
    const prevRaw = await env.REG.get('play:' + dupId);
    if (prevRaw) {
      let prev = null; try { prev = JSON.parse(prevRaw); } catch (e) {}
      if (prev) {
        const merged = Object.assign({}, prev, rec, {
          id: dupId, ts: prev.ts, first_ts: prev.first_ts || prev.ts,
          updated_at: new Date().toISOString(), dup_updates: (prev.dup_updates || 0) + 1
        });
        await env.REG.put('play:' + dupId, JSON.stringify(merged));
        const prevProfRaw = await env.REG.get('prof:' + dupId);
        if (prevProfRaw) {
          let pp = null; try { pp = JSON.parse(prevProfRaw); } catch (e) {}
          if (pp) {
            const nick = name.split(/\s+/)[0].slice(0, 30);
            Object.assign(pp, {
              nick, surname, place, level, position, years, days, looking_for: looking,
              height, weight, clubs, venues, photo: !!photoB64 || !!pp.photo,
              dob, age_years: ageYears, minor: merged.minor === true, guardian_ok: pp.guardian_ok === true,
              consent_at: pp.consent_at || new Date(ts).toISOString(), updated_at: new Date().toISOString()
            });
            await env.REG.put('prof:' + dupId, JSON.stringify(pp));
          }
        }
        if (nameKey) await env.REG.put(nameKey, dupId);
        return j({ ok: true, id: dupId, updated: true, profile: cProfile });
      }
    }
  }

  await env.REG.put('play:' + id, JSON.stringify(rec));
  // phone index for weekly RSVP (hashed; the raw number is never used as a key)
  if (phKey) await env.REG.put(phKey, id);
  if (nameKey) await env.REG.put(nameKey, id);

  if (cProfile) {
    const nick = name.split(/\s+/)[0].slice(0, 30);
    const prof = {
      id, ts, nick, surname, place, level, position, years, days, looking_for: looking,
      height, weight, clubs, venues,
      photo: !!photoB64, status: 'pending', consent_at: new Date(ts).toISOString(),
      dob, age_years: ageYears, minor: rec.minor === true, guardian_ok: false,
      gender, gov, city, areas: areasIn, opportunity, weight_kg: weightKgRaw, skills, prev_clubs: prevClubs
    };
    await env.REG.put('prof:' + id, JSON.stringify(prof));
    if (photoB64) await env.REG.put('photo:' + id, photoB64, { metadata: { type: photoType } });
  }
  return j({ ok: true, id, profile: cProfile });
}
