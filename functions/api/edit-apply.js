// Player submits his own edits after a one-time code. Nothing goes live here: the edit is stored
// as a pending request (papp:<id>) with old -> new per field, and the section admin approves it.
import { j, preflight, clean, sha256hex } from './_lib.js';
import { applyFields, diffProf, loadRecord, persist } from './_edit.js';

const ALLOWED = ['nick', 'surname', 'place', 'venues', 'level', 'position', 'years', 'days', 'looking_for', 'height', 'weight', 'clubs', 'consentPhoto'];

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const phone = clean(d.phone, 20);
  const code = clean(d.code, 8);
  if (!/^[0-9+\-\s()]{8,20}$/.test(phone)) return j({ ok: false, error: 'اكتب رقم الموبايل اللي سجلت بيه' }, 400);
  if (!/^[0-9]{6}$/.test(code)) return j({ ok: false, error: 'الكود 6 أرقام' }, 400);

  const digits = phone.replace(/[^0-9]/g, '');
  const id = await env.REG.get('byphone:' + (await sha256hex(digits)));
  if (!id) return j({ ok: false, error: 'الرقم ده مش مسجل عندنا' }, 404);

  const raw = await env.REG.get('ereq:' + id);
  if (!raw) return j({ ok: false, error: 'مفيش كود شغال بالرقم ده. اطلب كود من الأول.' }, 404);
  let req; try { req = JSON.parse(raw); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  if (req.active !== true || (req.expires || 0) < Date.now()) {
    return j({ ok: false, error: 'الكود خلصت مدته. اطلب كود جديد من الصفحة.' }, 403);
  }
  if ((req.tries || 0) >= 8) return j({ ok: false, error: 'محاولات كتير على الكود. اطلب كود جديد.' }, 429);
  if ((await sha256hex(code)) !== req.code_hash) {
    req.tries = (req.tries || 0) + 1;
    await env.REG.put('ereq:' + id, JSON.stringify(req));
    return j({ ok: false, error: 'الكود غلط' }, 400);
  }

  const rec = await loadRecord(env, id);
  if (!rec) return j({ ok: false, error: 'مفيش تسجيل بالرقم ده' }, 404);
  const { play, prof } = rec;

  // a player can send a few edits a day; more than that is not normal use
  const day = new Date().toISOString().slice(0, 10);
  const capKey = 'eself:' + id + ':' + day;
  const usedToday = parseInt(await env.REG.get(capKey) || '0', 10);
  if (usedToday >= 5) return j({ ok: false, error: 'بعته تعديلات كتير النهاردة. جرّب بكرة أو كلّم إدارة القسم.' }, 429);

  // validate against copies first, so a bad value never gets stored
  const tmpPlay = JSON.parse(JSON.stringify(play));
  const tmpProf = JSON.parse(JSON.stringify(prof));
  const a = applyFields(tmpPlay, tmpProf, d);
  if (!a.ok) return j({ ok: false, error: a.error }, a.code || 400);

  let photo = null;
  if (typeof d.photo === 'string' && d.photo) {
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(d.photo);
    if (!m) return j({ ok: false, error: 'الصورة غير صالحة' }, 400);
    if (m[2].length > 400000) return j({ ok: false, error: 'الصورة كبيرة' }, 400);
    if (d.consentPhoto !== true) return j({ ok: false, error: 'لازم توافق على ظهور الصورة' }, 400);
    photo = d.photo;
  }

  const fields = {};
  for (const k of ALLOWED) if (Object.prototype.hasOwnProperty.call(d, k)) fields[k] = d[k];
  const changes = diffProf(prof, tmpProf);
  if (!changes.length && !photo) return j({ ok: false, error: 'مفيش أي تغيير في البيانات' }, 400);

  // saving the edit form is the re-consent to the new notice, which covers the note
  if (prof.note_ok !== true) { prof.note_ok = true; prof.note_ok_at = new Date().toISOString(); }
  await persist(env, play, prof);

  const pending = { id, ts: Date.now(), fields, changes, photo, phone_last4: digits.slice(-4) };
  await env.REG.put('papp:' + id, JSON.stringify(pending));
  await env.REG.delete('ereq:' + id);   // the code is single use
  await env.REG.put(capKey, String(usedToday + 1), { expirationTtl: 60 * 60 * 30 });

  return j({ ok: true, pending: true, changes: changes.length, has_photo: !!photo });
}
