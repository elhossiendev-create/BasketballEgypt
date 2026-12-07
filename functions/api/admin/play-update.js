// Admin: edit one play registration and its profile card in place.
// Uses the shared edit module so the admin and the player's own edit endpoint behave the same.
import { j, preflight, isAdmin, clean } from '../_lib.js';
import { applyFields, applyPhoto, approvePendingPhoto, persist, loadRecord, STATUSES } from '../_edit.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);

  let d;
  try { d = await request.json(); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  const id = clean(d.id, 40);
  if (!id) return j({ ok: false, error: 'طلب غير صالح' }, 400);

  const rec = await loadRecord(env, id);
  if (!rec) return j({ ok: false, error: 'مفيش تسجيل بالرقم ده' }, 404);
  const { play, prof } = rec;

  if (d.approvePhoto === true) {
    const r = await approvePendingPhoto(env, prof, play);
    if (!r.ok) return j({ ok: false, error: r.error }, r.code || 400);
  }

  const a = applyFields(play, prof, d);
  if (!a.ok) return j({ ok: false, error: a.error }, a.code || 400);
  const ph = await applyPhoto(env, play, prof, d, { review: false });
  if (!ph.ok) return j({ ok: false, error: ph.error }, ph.code || 400);

  if (Object.prototype.hasOwnProperty.call(d, 'status')) {
    if (!STATUSES.includes(d.status)) return j({ ok: false, error: 'حالة غير صحيحة' }, 400);
    prof.status = d.status;
    if (d.status === 'approved' && !prof.published_at) prof.published_at = new Date().toISOString();
  }

  // admin-recorded guardian consent for a record under 18
  if (Object.prototype.hasOwnProperty.call(d, 'guardian_ok')) {
    if (d.guardian_ok === true) { prof.guardian_ok = true; prof.guardian_ok_at = new Date().toISOString(); }
    else { delete prof.guardian_ok; delete prof.guardian_ok_at; }
  }

  // admin-recorded opt-in for showing the note
  if (d.note_ok === true) { prof.note_ok = true; prof.note_ok_at = new Date().toISOString(); }
  if (d.note_ok === false) { delete prof.note_ok; delete prof.note_ok_at; }

  await persist(env, play, prof);
  return j({ ok: true, id, status: prof.status, published: prof.status === 'approved', photo_pending: !!prof.photo_pending });
}
