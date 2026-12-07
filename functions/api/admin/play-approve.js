// Admin: publish / unpublish a player profile. Publishing copies the card to pub:<id> (public read);
// unpublishing removes it at once (same-day removal). The sign-up record itself is untouched.
import { j, preflight, isAdmin, clean } from '../_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestPost({ request, env }) {
  const p = preflight(request); if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  let d; try { d = await request.json(); } catch (e) { return j({ ok: false }, 400); }
  const id = clean(d.id, 40);
  const action = clean(d.action, 12);
  if (!id || !['approve', 'reject', 'unpublish'].includes(action)) return j({ ok: false, error: 'طلب غير صالح' }, 400);

  const raw = await env.REG.get('prof:' + id);
  if (!raw) return j({ ok: false, error: 'مفيش بروفايل للطلب ده' }, 404);
  let prof; try { prof = JSON.parse(raw); } catch (e) { return j({ ok: false }, 400); }

  if (action === 'approve') {
    if (prof.minor === true && prof.guardian_ok !== true)
      return j({ ok: false, error: 'اللاعب أقل من 18 — سجّل موافقة ولي الأمر الأول' }, 400);
    prof.status = 'approved';
    prof.published_at = new Date().toISOString();
    await env.REG.put('prof:' + id, JSON.stringify(prof));
    const card = {
      id: prof.id, ts: prof.ts, nick: prof.nick, surname: prof.surname || '', place: prof.place, level: prof.level,
      position: prof.position, years: prof.years, days: prof.days, looking_for: prof.looking_for,
      height: prof.height || '', weight: prof.weight || '', clubs: prof.clubs || '',
      venues: Array.isArray(prof.venues) ? prof.venues : [],
      photo: !!prof.photo
    };
    await env.REG.put('pub:' + id, JSON.stringify(card));
  } else {
    prof.status = action === 'reject' ? 'rejected' : 'hidden';
    await env.REG.put('prof:' + id, JSON.stringify(prof));
    await env.REG.delete('pub:' + id);
  }
  return j({ ok: true, id, status: prof.status });
}
