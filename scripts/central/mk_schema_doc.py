from docx import Document
from docx.shared import Pt,RGBColor,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=Document()
sec=d.sections[0]; sec.left_margin=sec.right_margin=Cm(2); sec.top_margin=sec.bottom_margin=Cm(2)
st=d.styles['Normal']; st.font.name='Arial'; st.font.size=Pt(11)
st.element.rPr.rFonts.set(qn('w:cs'),'Arial')
def rtl(p):
    pPr=p._p.get_or_add_pPr(); b=OxmlElement('w:bidi'); pPr.append(b); p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
def runs(p,t,**k):
    r=p.add_run(t); r.font.name='Arial'; r._r.get_or_add_rPr().append(OxmlElement('w:rtl')); 
    if k.get('b'): r.bold=True
    if k.get('c'): r.font.color.rgb=RGBColor.from_string(k['c'])
    if k.get('s'): r.font.size=Pt(k['s'])
    return r
def P(t,**k):
    p=d.add_paragraph(); rtl(p); runs(p,t,**k); p.paragraph_format.space_after=Pt(5); return p
def H(t,l=1):
    p=d.add_paragraph(); rtl(p); runs(p,t,b=True,c='E8590C' if l==1 else '1B2A41',s=17 if l==1 else 13); p.paragraph_format.space_before=Pt(12); p.paragraph_format.keep_with_next=True
def B(t):
    p=d.add_paragraph(); rtl(p); p.paragraph_format.right_indent=Cm(0.6); p.paragraph_format.first_line_indent=Cm(-0.4); runs(p,'• '+t); p.paragraph_format.space_after=Pt(3)
def shade(c,col):
    tcPr=c._tc.get_or_add_tcPr(); s=OxmlElement('w:shd'); s.set(qn('w:val'),'clear'); s.set(qn('w:fill'),col); tcPr.append(s)
def CODE(t):
    tb=d.add_table(rows=1,cols=1); tb.style='Table Grid'; c=tb.rows[0].cells[0]; shade(c,'F3F3F3')
    c.paragraphs[0].text=''
    for i,l in enumerate(t.strip('\n').split('\n')):
        p=c.paragraphs[0] if i==0 else c.add_paragraph()
        p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.space_after=Pt(0)
        r=p.add_run(l); r.font.name='Courier New'; r.font.size=Pt(8.5)
        r._r.get_or_add_rPr().rFonts.set(qn('w:cs'),'Courier New')
    d.add_paragraph().paragraph_format.space_after=Pt(2)
def TBL(rows,widths=None,hdr=True):
    tb=d.add_table(rows=len(rows),cols=len(rows[0])); tb.style='Table Grid'
    tp=tb._tbl.tblPr; bi=OxmlElement('w:bidiVisual'); tp.append(bi)
    for i,r in enumerate(rows):
        for j,t in enumerate(r):
            c=tb.rows[i].cells[j]; p=c.paragraphs[0]; rtl(p); runs(p,str(t),b=(hdr and i==0),s=9.5)
            if hdr and i==0: shade(c,'FFF4E8')
    if widths:
        for r in tb.rows:
            for j,w in enumerate(widths): r.cells[j].width=Cm(w)
    d.add_paragraph().paragraph_format.space_after=Pt(2)
from docx.shared import Cm
H('قاعدة البيانات المركزية: مخطط العلاقات والجداول')
P('هذا الملف يرد على نقاطك العشر. فيه ما هو موجود فعلاً، وما هو ناقص، ومخطط الجداول (ERD)، ثم اقتراح تجربة على بطولة واحدة. لم يتغير شيء في الموقع المنشور، وكل ما هنا في نسخة تطوير منفصلة.')
H('1. نقاطك العشر: الموجود والناقص',2)
TBL([['النقطة','الموجود الآن (تجربة الجيزة)','الناقص'],
['1. الأندية منفصلة عن الفرق','موجود. جدول للأندية وجدول للفرق (27 نادياً و83 فريقاً في الجيزة).','إضافة المنطقة والاسم الإنجليزي للنادي.'],
['2. بطولة ومراحل ومجموعات','البطولة والمراحل موجودة. المجموعات غير موجودة كجدول.','جدول المجموعات. المجموعات المعروضة في الموقع تقديرية، نجمّع الفرق التي لعبت معاً. لا أعرف التقسيم الرسمي، ومحتاج أن يأتي من الاتحاد.'],
['3. جدول مباريات مستقل','موجود. 594 مباراة، كل مباراة صف واحد بتاريخ ووقت وملعب وفريقين ونتيجة وحالة.','ربط الملعب بجدول الملاعب بدل النص.'],
['4. ترتيب تلقائي','موجود. يُحسب من المباريات بقاعدة 2/1 وقاعدة الانسحاب. طابق الجدول المنشور في 158 صف من 158.','ترتيب الفاصل بين فريقين بنفس النقاط والفارق (المواجهة المباشرة). تخزين الترتيب بعد الحساب.'],
['5. تعديل وتأجيل مع سجل','الحالة "مؤجلة" موجودة كقيمة فقط.','غير موجود. لا شاشة تعديل ولا سجل تغييرات. التصميم جاهز (جدول match_history) لكن لم يُبنَ.'],
['6. سجل مراجعة بالمستخدم وقبل/بعد','غير موجود.','غير موجود. التصميم جاهز (audit_log).'],
['7. صلاحيات وأدوار','غير موجود.','غير موجود. التصميم جاهز (مستخدمون وأدوار وصلاحيات، يمكن تحديدها بمنطقة أو بطولة).'],
['8. كل الصفحات من API','غير موجود. المعاينة صفحات ثابتة تُولَّد من القاعدة، وليست API حياً.','API حقيقي. يحتاج خادماً. الخيار المقترح خدمة Cloudflare المجانية التي نستخدمها، وأحتاج أن أتحقق من حدود خطتها المجانية قبل أن أعدك بها.'],
['9. الحفاظ على كل البيانات','النظام الجديد يقرأ نسخة مجمّدة من الصفحات ولا يعدّل المصدر. كل صف يحتفظ بنصه الأصلي. الجيزة فقط.','جدولا import_batches وlegacy_rows ليبقى أصل كل صف. استيراد القاهرة والمحافظات الأخرى لم يبدأ.'],
['10. قابل للتوسع','التصميم يفصل الموسم والمنطقة والفئة والبطولة. الجيزة 16 فئة تعمل.','لم نجرّب منطقة ثانية. أول اختبار حقيقي سيكون القاهرة.']],[3.4,6.3,6.8])
H('2. مخطط العلاقات (ERD)',2)
P('الصورة المرفقة بجانب هذا الملف (erd.png) وفي الصفحة التالية. كل مربع جدول. السهم الذي ينتهي بخط واحد هو جانب "واحد"، والذي ينتهي بثلاثة خطوط هو جانب "كثير". مثال: النادي الواحد له فرق كثيرة. ألوان الجداول: برتقالي للأساسيات (الأندية والفرق والمباريات والملاعب)، أزرق للبطولات (الموسم والمنطقة والفئة والمراحل والمجموعات والقواعد)، أخضر للمستخدمين والسجلات، رمادي للترتيب المحفوظ والبيانات القديمة.')
d.add_picture('/tmp/central/erd.png',width=Cm(16.5))
d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
H('3. الجداول وحقولها',2)
P('PK مفتاح أساسي. FK مفتاح خارجي (يشير إلى جدول آخر). النص الكامل بالإنجليزية في ملف schema_v2.sql.',s=10)
TBL([['الجدول','وظيفته','الحقول الأساسية'],
['seasons','الموسم','id (PK)، label، starts_on، ends_on'],
['regions','المنطقة، ويمكن أن تتبع منطقة أكبر','id (PK)، name_ar، name_en، parent_region_id (FK)'],
['age_groups','الفئة العمرية والجنس وهل تُعرض النتائج','id (PK)، code، max_age، gender، results_allowed، team_level_only'],
['clubs','النادي','id (PK)، name_ar، name_en، slug، region_id (FK)'],
['teams','فريق تابع لنادي (أ، ب، 1، 2)','id (PK)، club_id (FK)، squad_label، name_ar'],
['venues','الملاعب','id (PK)، name_ar، region_id (FK)، map_url'],
['scoring_rules','قواعد النقاط: فوز 2، خسارة 1، انسحاب 20-0 والمنسحب صفر، وترتيب الفاصل','id (PK)، win_pts، loss_pts، walkover_loser_pts وغيرها'],
['tournaments','بطولة = موسم + منطقة + فئة + قواعد','id (PK)، season_id، region_id، age_group_id، scoring_rule_id (كلها FK)'],
['stages','مرحلة داخل البطولة (تمهيدي، ثاني، قبل نهائي)','id (PK)، tournament_id (FK)، ordinal، has_standings'],
['groups','مجموعة داخل المرحلة','id (PK)، stage_id (FK)، is_official'],
['group_teams','أي فريق في أي مجموعة','group_id وteam_id (PK مركّب، وكلاهما FK)'],
['matches','المباراة','id (PK)، tournament_id، stage_id، group_id، venue_id، team_a_id، team_b_id (كلها FK)، التاريخ، الوقت، النتيجة، status، is_walkover، version'],
['match_history','كل تعديل أو تأجيل على مباراة','id (PK)، match_id (FK)، changed_by (FK)، changed_at، change_type، old_values، new_values، reason'],
['standings','الترتيب المحسوب (يُعاد حسابه، لا يُكتب باليد)','group_id وteam_id (PK مركّب)، لعب، فوز، خسارة، له، عليه، الفارق، النقاط، المركز'],
['users / roles / permissions','من يدخل وماذا يفعل','users.id، roles.id، permissions.id (PK)، وجداول الربط role_permissions وuser_roles (يمكن تحديد المنطقة أو البطولة)'],
['audit_log','كل تغيير في أي جدول: من ومتى وقبل وبعد','id (PK)، user_id (FK)، action، table_name، row_id، before_json، after_json'],
['import_batches / legacy_rows','أصل كل بيانات قديمة دخلت النظام','legacy_rows.batch_id (FK)، source_page، raw (النص الأصلي)'],
['api_tokens','مفاتيح الدخول للـAPI','id (PK)، user_id (FK)، token_hash، scope']],[3.5,5.2,7.8])
H('4. ما أراه ناقصاً بصراحة',2)
B('سجل التعديل وسجل المراجعة والصلاحيات والـAPI: تصميم فقط، لا كود. هذا أكبر جزء من العمل المتبقي.')
B('المجموعات الرسمية: بياناتنا لا تحتويها، والمعروض تقدير.')
B('جدول التجربة الحالي (schema.sql) أبسط من هذا المخطط. سننقل الجيزة إلى المخطط الجديد في التجربة، دون لمس الموقع.')
B('الصفحات الحالية بنص مكتوب بالكود. التحويل إلى API يكون صفحة صفحة، والصفحة القديمة تبقى حتى تتطابق الجديدة معها.')
H('5. التجربة على بطولة واحدة',2)
P('الاقتراح: ناشئين تحت 16 سنة في الجيزة (30 مباراة، 27 فريقاً، فيها 3 حالات انسحاب، فهي تختبر القاعدة). الخطوات:')
B('استيراد البطولة في المخطط الجديد، مع حفظ الصف الأصلي لكل مباراة. المطابقة: عدد المباريات والترتيب مقابل الصفحة المنشورة.')
B('تأجيل مباراة وتعديل نتيجة من خلال النظام، والتأكد أن الترتيب يُعاد حسابه وأن سجل التغيير وسجل المراجعة يسجلان المستخدم والقيمة قبل وبعد.')
B('توليد صفحة المعاينة للبطولة من القاعدة ومقارنتها بالصفحة الحية صفاً بصف.')
B('إثبات الصلاحيات: مستخدم بدور "عرض فقط" يُرفض تعديله.')
P('النجاح يعني: صفر فروق في المطابقة، وكل تعديل ظاهر في السجل. بعدها نقرر معاً هل نكمل لباقي الفئات. لا شيء من هذا ينشر أو يغيّر الصفحات الحية.')
d.save('/downloads/مخطط-قاعدة-البيانات-المركزية.docx')
