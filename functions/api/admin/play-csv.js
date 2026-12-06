import { j, preflight, isAdmin, CORS, weightGroup, WEIGHT_AR } from '../_lib.js';

const PLACE_AR = { helmeya: 'مركز شباب الحلمية', 'rawd-elfarag': 'مركز شباب روض الفرج', rodelfarag: 'مركز شباب روض الفرج' };
const LEVEL_AR = { white: 'أبيض', beginner: 'مبتدئ', intermediate: 'متوسط', advanced: 'متقدم', world: 'عالمي' };
const AGE_AR = { 'under-18': 'تحت 18', '18-24': 'من 18 إلى 24', '25-34': 'من 25 إلى 34', '35-44': 'من 35 إلى 44', '45+': 'كبار السن +45' };

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const p = request.method === 'OPTIONS' ? new Response(null, { status: 204, headers: CORS }) : null;
  if (p) return p;
  if (!(await isAdmin(request, env))) return j({ ok: false, error: 'مفتاح غير صحيح' }, 401);
  const rows = [];
  let cursor;
  do {
    const r = await env.REG.list({ prefix: 'play:', limit: 1000, cursor });
    for (const k of r.keys) {
      const v = await env.REG.get(k.name);
      if (v) { try { rows.push(JSON.parse(v)); } catch (e) {} }
    }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  rows.sort((a, b) => b.ts - a.ts);
  const q = s => '"' + String(s == null ? '' : s).replace(/"/g, '""') + '"';
  const head = ['التاريخ', 'المكان', 'الاسم', 'اللقب', 'الموبايل', 'الفئة العمرية', 'المستوى', 'المركز', 'بتلعب من سنة', 'الأيام', 'بتدور على إيه', 'الطول', 'الوزن', 'أندية سابقة', 'موافقة البروفايل', 'موافقة الصورة', 'ملاحظة', 'الموافقة'];
  const POS_AR = { any: 'أي مركز', '1': '1', '2': '2', '3': '3', '4': '4', '5': '5' };
  const LOOK_AR = { '': 'مش محدد', group: 'مجموعة', friendly: 'مباريات ودية', training: 'تمرين', zero: 'من الصفر' };
  const lines = [head.map(q).join(',')];
  for (const r of rows) {
    const dt = new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Africa/Cairo' });
    lines.push([dt, PLACE_AR[r.place] || r.place, r.name, r.surname || '', r.phone, AGE_AR[r.age] || r.age, LEVEL_AR[r.level] || r.level,
      POS_AR[r.position] || r.position || '', r.years || '', r.days || '', LOOK_AR[r.looking_for] || '',
      r.height || '', (WEIGHT_AR[weightGroup(r.weight)] || ''), r.clubs || '',
      r.consent_profile ? 'نعم' : 'لا', r.consent_photo ? 'نعم' : 'لا', r.note, r.consent ? 'نعم' : 'لا'].map(q).join(','));
  }
  return new Response('\ufeff' + lines.join('\r\n'), {
    headers: {
      'content-type': 'text/csv; charset=utf-8',
      'content-disposition': 'attachment; filename="play-signups.csv"',
      'cache-control': 'no-store',
      ...CORS
    }
  });
}
