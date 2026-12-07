# -*- coding: utf-8 -*-
"""Add the new required player fields (gender, governorate, city, areas, opportunity, weight in kg,
skills, previous clubs) to the two sign-up forms, and send them to /api/play.
Idempotent: pages already carrying data-pf2='1' are skipped."""
import os, sys

ROOT = '/tmp/gm'
GOVS = ['القاهرة', 'الجيزة', 'الإسكندرية', 'القليوبية', 'الشرقية', 'الدقهلية', 'دمياط', 'الغربية',
        'المنوفية', 'البحيرة', 'كفر الشيخ', 'بورسعيد', 'الإسماعيلية', 'السويس', 'شمال سيناء',
        'جنوب سيناء', 'الفيوم', 'بني سويف', 'المنيا', 'أسيوط', 'سوهاج', 'قنا', 'الأقصر', 'أسوان',
        'البحر الأحمر', 'الوادي الجديد', 'مطروح']
AREAS = ['التجمع الأول', 'التجمع الخامس', 'مدينة نصر', 'المعادي', 'المعادي الجديدة', 'وسط البلد',
         'العباسية', 'شبرا', 'حلمية الزيتون', 'روض الفرج', 'الزمالك', 'الدقي', 'المهندسين', 'شبرا الخيمة',
         '6 أكتوبر', 'الشيخ زايد', 'حدائق أكتوبر', 'سموحة', 'سبورتنج', 'العجمي', 'المنصورة', 'طنطا', 'المنيا', 'أسيوط']
SKILLS = [('shooting', 'التسديد'), ('passing', 'التمرير'), ('dribbling', 'المحاورة'), ('defense', 'الدفاع'),
          ('rebounding', 'المتابعة'), ('fitness', 'اللياقة'), ('offball', 'التحرك بدون كرة'), ('teamplay', 'اللعب الجماعي')]
LEVELS = [('beginner', 'مبتدئ'), ('intermediate', 'متوسط'), ('advanced', 'متقدم'), ('excellent', 'متميز')]
OPPS = [('group', 'مجموعة ألعب معاها'), ('friendly', 'مباريات ودية'), ('training', 'تمرين'),
        ('zero', 'أبدأ من الصفر'), ('team', 'فريق رسمي'), ('academy', 'أكاديمية')]


def build(en):
    t = (lambda ar, eng: eng) if en else (lambda ar, eng: ar)
    h = ["<div data-pf2='1' style='border:1px solid #E8590C;border-radius:14px;padding:14px;margin:14px 0;background:#FFF4E8'>"]
    h.append('<h3 style="margin:0 0 4px;color:#1B2A41">%s</h3>' % t('بيانات اللاعب', 'Player details'))
    h.append('<p style="margin:0 0 10px;color:#555;font-size:13px">%s</p>' %
             t('الحقول اللي عليها * مطلوبة. الاسم الأول بس هو اللي يظهر علني.', 'Fields with * are required. Only your first name is shown publicly.'))
    h.append('<div class="row2"><div><label for="pf-gender">%s *</label><select id="pf-gender"><option value="">—</option>'
             '<option value="male">%s</option><option value="female">%s</option></select></div>'
             % (t('النوع', 'Gender'), t('رجال', 'Male'), t('سيدات', 'Female')))
    h.append('<div><label for="pf-gov">%s *</label><select id="pf-gov"><option value="">—</option>%s</select></div></div>'
             % (t('المحافظة', 'Governorate'), ''.join('<option value="%s">%s</option>' % (g, g) for g in GOVS)))
    h.append('<div class="row2"><div><label for="pf-city">%s *</label><input type="text" id="pf-city" maxlength="60"></div>'
             % t('المدينة / المنطقة', 'City / area'))
    h.append('<div><label for="pf-opp">%s *</label><select id="pf-opp"><option value="">—</option>%s</select></div></div>'
             % (t('نوع الفرصة المطلوبة', 'Opportunity wanted'), ''.join('<option value="%s">%s</option>' % (v, l) for v, l in OPPS)))
    h.append('<label>%s *</label><div class="gbvs" id="pf-areas">%s</div>' %
             (t('المناطق اللي عايز تلعب فيها', 'Areas you want to play in'),
              ''.join('<label class="gbv"><input type="checkbox" class="pfa" value="%s"> %s</label>' % (a, a) for a in AREAS)))
    h.append('<div class="row2"><div><label for="pf-weight">%s *</label><input type="number" id="pf-weight" min="20" max="200" inputmode="numeric" placeholder="80"></div>'
             % t('الوزن بالكيلو', 'Weight (kg)'))
    h.append('<div><label for="pf-skills-note">&nbsp;</label><p class="gbmeta" style="margin:6px 0">%s</p></div></div>'
             % t('الوزن رقم بالكيلو (20–200).', 'Weight as a number in kg (20-200).'))
    h.append('<h3 style="margin:14px 0 4px;color:#1B2A41">%s</h3>' % t('تقييمك لنفسك في المهارات (اختياري)', 'Your self-rated skills (optional)'))
    h.append('<p class="gbmeta" style="margin:0 0 8px">%s</p>' %
             t('ده تقييمك انت لنفسك، مش تقييم من الموقع.', 'This is your own self-rating, not the site\'s assessment.'))
    h.append('<div class="row2">')
    for i, (k, lab) in enumerate(SKILLS):
        h.append('<div><label for="pf-sk-%s">%s</label><select id="pf-sk-%s" class="pfsk" data-k="%s"><option value="">—</option>%s</select></div>'
                 % (k, lab, k, k, ''.join('<option value="%s">%s</option>' % (v, l) for v, l in LEVELS)))
        if i % 2 == 1:
            h.append('</div><div class="row2">')
    h.append('</div>')
    h.append('<h3 style="margin:14px 0 4px;color:#1B2A41">%s</h3>' % t('أندية لعبت فيها قبل كده (اختياري)', 'Clubs you played for before (optional)'))
    for n in (1, 2):
        h.append('<div class="row2"><div><label for="pf-cl%d">%s</label><input type="text" id="pf-cl%d" maxlength="60"></div>'
                 '<div><label for="pf-tr%d">%s</label><input type="text" id="pf-tr%d" maxlength="60"></div></div>'
                 % (n, t('النادي', 'Club'), n, n, t('البطولة ومستوى المشاركة', 'Competition and level of participation'), n))
    h.append('</div>')
    return ''.join(h)


def patch(rel, en):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding='utf8').read()
    if "data-pf2='1'" in s:
        print('already', rel); return
    anchor = '<div class="warn">'
    if anchor not in s:
        print('no anchor', rel); return
    s = s.replace(anchor, build(en) + anchor, 1)
    # payload
    s = s.replace("dob:document.getElementById('gb-dob').value,minor_ack:document.getElementById('gb-minor').checked,",
                  "dob:document.getElementById('gb-dob').value,minor_ack:document.getElementById('gb-minor').checked,"
                  "gender:document.getElementById('pf-gender').value,gov:document.getElementById('pf-gov').value,"
                  "city:document.getElementById('pf-city').value.trim(),opportunity:document.getElementById('pf-opp').value,"
                  "areas:Array.prototype.map.call(document.querySelectorAll('.pfa:checked'),function(x){return x.value}),"
                  "weight_kg:document.getElementById('pf-weight').value.trim(),"
                  "skills:(function(){var o={};document.querySelectorAll('.pfsk').forEach(function(s){if(s.value)o[s.dataset.k]=s.value});return Object.keys(o).length?o:null})(),"
                  "prev_clubs:[{club:document.getElementById('pf-cl1').value.trim(),tournament:document.getElementById('pf-tr1').value.trim()},"
                  "{club:document.getElementById('pf-cl2').value.trim(),tournament:document.getElementById('pf-tr2').value.trim()}].filter(function(x){return x.club||x.tournament}),", 1)
    # validation right after the dob check
    s = s.replace("if(!d.place||d.name.length<3||",
                  "if(!d.gender||!d.gov||d.city.length<2||!d.opportunity||!d.areas.length){m.textContent='كمّل بيانات اللاعب المطلوبة (النوع، المحافظة، المدينة، الفرصة، منطقة واحدة على الأقل)';m.style.color='#b91c1c';return;}\n"
                  "if(!/^[0-9]{2,3}$/.test(d.weight_kg)||+d.weight_kg<20||+d.weight_kg>200){m.textContent='الوزن لازم يكون رقم بالكيلو بين 20 و200';m.style.color='#b91c1c';return;}\n"
                  "if(!d.place||d.name.length<3||", 1)
    open(p, 'w', encoding='utf8').write(s)
    print('patched', rel)


patch('p/gb-register.html', False)
patch('en/p/en-gb-register.html', True)
