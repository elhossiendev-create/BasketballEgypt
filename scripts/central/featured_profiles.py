# -*- coding: utf-8 -*-
"""Featured coach / referee profiles submitted by the owner (no phone, no email on the page).
Rows live in the DB (coaches / officials) so the nightly rebuild keeps them; the pages get a
<!--FEATURED-COACHES--> / <!--FEATURED-REFS--> block rendered from those rows.
Usage: featured_profiles.py ROOT
"""
import html, io, os, re, sqlite3, sys, datetime

R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/') + '/'
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
TODAY = datetime.date.today().isoformat()

COACH = dict(name='طارق محمود محمد', branch='القاهرة',
             bio='فرق ٢٠١٣ و٢٠١٤ و١٦ بنات — الأهلي، البترول، الصيد، ريمو.')
REF = dict(name='أحمد شريف مصطفى', branch='كفر الشيخ')

# --- 1) keep the rows in the DB (idempotent) ---------------------------------
cur = db.execute("select id from coaches where name=? and source_kind='submitted_profile'", (COACH['name'],)).fetchone()
if cur:
    db.execute("update coaches set branch=?, bio=?, highlight_me=1, fetched_at=? where id=?", (COACH['branch'], COACH['bio'], TODAY, cur['id']))
else:
    db.execute("""insert into coaches (name, honorific, grade, branch, gender_inferred, source_kind, source_url, fetched_at, highlight_me, bio, note)
                  values (?, 'كابتن', NULL, ?, 'M', 'submitted_profile', 'submitted_profile', ?, 1, ?, 'ملف مقدَّم من صاحب الحساب')""",
               (COACH['name'], COACH['branch'], TODAY, COACH['bio']))
ref = db.execute("select id from officials where name=? and source_url='submitted_profile'", (REF['name'],)).fetchone()
if ref:
    db.execute("update officials set branch=?, fetched_at=?, note=NULL where id=?", (REF['branch'], TODAY, ref['id']))
else:
    db.execute("""insert into officials (category, name, grade, branch, gender_inferred, note, source_url, fetched_at, display_order)
                  values ('referee', ?, NULL, ?, 'M', NULL, 'submitted_profile', ?, 0)""",
               (REF['name'], REF['branch'], TODAY))
db.commit()

# --- 2) render the blocks ----------------------------------------------------
CARD = ('<div style="border:1px solid #E2C4A0;border-radius:12px;padding:12px 14px;background:#FFF4E8;margin:8px 0">'
        '<div style="font-weight:800;color:#1B2A41;font-size:16px">{name}</div>'
        '<div style="font-size:13px;color:#8a6d3b;margin:2px 0 6px">{kind} · {branch}</div>'
        '{bio_html}</div>')

GOV_EN = {'القاهرة': 'Cairo', 'الجيزة': 'Giza', 'الإسكندرية': 'Alexandria', 'كفر الشيخ': 'Kafr El-Sheikh',
          'الدقهلية': 'Dakahlia', 'الغربية': 'Gharbia', 'الشرقية': 'Sharqia', 'أسيوط': 'Asyut',
          'بورسعيد': 'Port Said', 'البحيرة': 'Beheira', 'قنا': 'Qena', 'دمياط': 'Damietta'}

def block(title, note, rows, kind_ar, lang='ar'):
    inner = ''
    for r in rows:
        bio = (r['bio'] or '').strip()
        br = (r['branch'] or '')
        if lang == 'en': br = GOV_EN.get(br, br)
        inner += CARD.format(name=E(r['name']), kind=kind_ar, branch=E(br),
                             bio_html=('<p style="margin:0;line-height:1.9;color:#1B2A41;font-size:14px">%s</p>' % E(bio)) if bio else '')
    return ('<section id="featured-profiles" dir="rtl" style="margin:10px 0 16px"><h2 style="color:#1B2A41;margin:6px 0">%s</h2>'
            '<p style="font-size:13px;color:#6b7280;margin:0 0 6px">%s</p>%s</section>' % (E(title), E(note), inner))

coaches = db.execute("select name, branch, bio from coaches where source_kind='submitted_profile' order by id").fetchall()
refs = db.execute("select name, branch, note as bio from officials where source_url='submitted_profile' order by id").fetchall()

def put(path, marker, html_block):
    p = R + path
    if not os.path.exists(p): print('missing', path); return
    s = io.open(p, encoding='utf-8').read()
    if '<!--%s-->' % marker in s:
        s2 = re.sub(r'<!--%s-->.*?<!--/%s-->' % (marker, marker), lambda m: '<!--%s-->' % marker + html_block + '<!--/%s-->' % marker, s, count=1, flags=re.S)
    else:
        m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
        pos = m.end() if m else s.find('<body')
        s2 = s[:pos] + '<!--%s-->' % marker + html_block + '<!--/%s-->' % marker + s[pos:]
    if s2 != s:
        io.open(p, 'w', encoding='utf-8').write(s2); print('updated', path)

if coaches:
    put('p/coaches.html', 'FEATURED-COACHES', block('ملفات مقدَّمة: مدربون', 'بيانات مقدَّمة من أصحابها. التواصل عن طريق الموقع فقط.', coaches, 'مدرب'))
    put('en/p/en-coaches.html', 'FEATURED-COACHES', block('Submitted profiles: coaches', 'Details supplied by the people themselves. Contact goes through the site only.', coaches, 'Coach', 'en'))
if refs:
    put('p/referees.html', 'FEATURED-REFS', block('ملفات مقدَّمة: حكام', 'بيانات مقدَّمة من أصحابها. التواصل عن طريق الموقع فقط.', refs, 'حكم'))
    put('en/p/en-referees.html', 'FEATURED-REFS', block('Submitted profiles: referees', 'Details supplied by the people themselves. Contact goes through the site only.', refs, 'Referee', 'en'))
print('coaches featured:', len(coaches), '| referees featured:', len(refs))
