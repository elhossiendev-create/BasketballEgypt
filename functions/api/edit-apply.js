// Player saves his own edits after the admin activated his one-time code.
// Field changes go live at once for a published card; a new photo waits in photonew:<id> for admin approval.
import { j, preflight, clean, sha256hex } from './_lib.js';
import { applyFields, applyPhoto, persist, loadRecord, diffProf } from './_edit.js';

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
  if (!raw) return j({ ok: false, error: 'مفيش طلب تعديل بالرقم ده. اطلب كود من الأول.' }, 404);
  let req; try { req = JSON.parse(raw); } catch (e) { return j({ ok: false, error: 'طلب غير صالح' }, 400); }
  if (req.active !== true || (req.expires || 0) < Date.now()) {
    return j({ ok: false, error: 'الطلب لسه مستني موافقة الإدارة، أو المدة خلصت. اطلب كود جديد.' }, 403);
  }
  if ((req.tries || 0) >= 8) return j({ ok: false, error: 'محاولات كتير على الكود. اطلب كود جديد.' }, 429);
  const h = await sha256hex(code);
  if (h !== req.code_hash) {
    req.tries = (req.tries || 0) + 1;
    await env.REG.put('ereq:' + id, JSON.stringify(req));
    return j({ ok: false, error: 'الكود غلط' }, 400);
  }

  const rec = await loadRecord(env, id);
  if (!rec) return j({ ok: false, error: 'مفيش تسجيل بالرقم ده' }, 404);
  const { play, prof } = rec;

  // a player can edit his own record a few times a day; more than that is not normal use
  const day = new Date().toISOString().slice(0, 10);
  const capKey = 'eself:' + id + ':' + day;
  const usedToday = parseInt(await env.REG.get(capKey) || '0', 10);
  if (usedToday >= 5) return j({ ok: false, error: 'عدّلت بياناتك كتير النهاردة. جرّب بكرة أو كلّم إدارة القسم.' }, 429);

  const prevProf = JSON.parse(JSON.stringify(prof));
  const prevPlay = JSON.parse(JSON.stringify(play));

  const a = applyFields(play, prof, d);
  if (!a.ok) return j({ ok: false, error: a.error }, a.code || 400);
  const ph = await applyPhoto(env, play, prof, d, { review: true });
  if (!ph.ok) return j({ ok: false, error: ph.error }, ph.code || 400);

  await persist(env, play, prof);
  await env.REG.delete('ereq:' + id);   // the code is single use
  await env.REG.put(capKey, String(usedToday + 1), { expirationTtl: 60 * 60 * 30 });

  // change log for the admin panel: what changed, from what, and the record as it was (for revert)
  const changes = diffProf(prevProf, prof);
  if (changes.length) {
    const ts = Date.now();
    await env.REG.put('elog:' + id + ':' + ts, JSON.stringify({ id, ts, by: 'player', changes, prev: { prof: prevProf, play: prevPlay } }),
      { expirationTtl: 90 * 24 * 60 * 60 });
  }
  return j({ ok: true, photo_pending: !!prof.photo_pending, published: prof.status === 'approved', changes: changes.length });
}
