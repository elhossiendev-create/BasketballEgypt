# -*- coding: utf-8 -*-
import sqlite3,sys,html,re,os,io,json
sys.path.insert(0,'/tmp/central')
import match_state as MS  # single source of truth for match state
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
TID=115
GROUPS=[(g['id'],g['name_ar']) for g in db.execute("select g.id,g.name_ar from groups g join stages s on s.id=g.stage_id where s.tournament_id=? order by g.id",(TID,))]
LETTER={GROUPS[0][0]:'A',GROUPS[1][0]:'B',GROUPS[2][0]:'C'}
# FIBA's own round names for knockout matches it has labelled (per match, not per stage)
CLS_AR={5168:'تحديد المركزين ٩–١٠',5169:'ربع النهائي',5170:'ربع النهائي',5171:'ربع النهائي',5172:'ربع النهائي',
        5177:'تحديد المراكز',5178:'تحديد المراكز',5179:'تحديد المراكز',5180:'النهائي'}
CLS_EN={5168:'Classification 9-10',5169:'Quarter-finals',5170:'Quarter-finals',5171:'Quarter-finals',5172:'Quarter-finals',
        5177:'Classification',5178:'Classification',5179:'Classification',5180:'Final'}
def glab_ar(m):
    gid=m.get('group_id') if isinstance(m,dict) else m
    mid=m.get('id') if isinstance(m,dict) else None
    try: mid=int(mid)
    except (TypeError,ValueError): pass
    if mid in CLS_AR: return CLS_AR[mid]
    return ('المجموعة %s' % LETTER[gid]) if gid in LETTER else 'الأدوار الإقصائية'
def glab_en(m):
    gid=m.get('group_id') if isinstance(m,dict) else m
    mid=m.get('id') if isinstance(m,dict) else None
    try: mid=int(mid)
    except (TypeError,ValueError): pass
    if mid in CLS_EN: return CLS_EN[mid]
    return ('Group %s' % LETTER[gid]) if gid in LETTER else 'Knockout'
teams=[]
for gid,gn in GROUPS:
    for r in db.execute("""select t.id,t.name_ar,c.name_ar club,c.governorate country from group_teams gt join teams t on t.id=gt.team_id left join clubs c on c.id=t.club_id where gt.group_id=? order by gt.rowid""",(gid,)):
        try:
            from wbla_team_data import DATA as _TD
        except Exception:
            _TD = {}
        _cd = _TD.get(r['id']) or {}
        teams.append(dict(id=r['id'],ar=r['name_ar'],club=r['club'] or r['name_ar'],
                          country=_cd.get('country_ar') or r['country'] or '',
                          country_en=_cd.get('country_en') or '',gid=gid,letter=LETTER[gid]))
EN_NAME={'Al Ahly Sporting Club (الأهلي)':'Al Ahly Sporting Club','C.N.S.S. (سي إن إس إس)':'CNSS','FBA - Friend’s Basketball Association (إف بي إيه)':'FBA','BRAVEHEARTS Basketball Club (بريف هارتس)':'BRAVEHEARTS Basketball Club','Ferroviario Maputo (فيروفياريو مابوتو)':'Ferroviario Maputo','فاير بول أتلتيك (Fireball)':'Fireball','KPA Women´s Basketball Team (هيئة الموانئ الكينية)':'KPA','مجموعة رواندا للطاقة (REG)':'REG','APR WOMEN BBC (الجيش الرواندي)':'APR','Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)':'Clube Desportivo 1° de Agosto','F.A.P Women (القوات المسلحة والشرطة)':'FAP','MFM Queens Basketball Basketball (إم إف إم كوينز)':'MFM Queens Basketball'}
SHORT_AR={'Al Ahly Sporting Club (الأهلي)':'الأهلي (Al Ahly Sporting Club)','C.N.S.S. (سي إن إس إس)':'C.N.S.S. (سي إن إس إس)',
'FBA - Friend’s Basketball Association (إف بي إيه)':'فريندز (FBA)','BRAVEHEARTS Basketball Club (بريف هارتس)':'BRAVEHEARTS Basketball Club (بريف هارتس)',
'Ferroviario Maputo (فيروفياريو مابوتو)':'Ferroviario Maputo (فيروفياريو مابوتو)','Fireball (فاير بول)':'Fireball (فاير بول)',
'KPA Women´s Basketball Team (هيئة الموانئ الكينية)':'الموانئ الكينية (KPA)','مجموعة رواندا للطاقة (REG)':'رواندا للطاقة (REG)',
'APR WOMEN BBC (الجيش الرواندي)':'الجيش الرواندي (APR)','Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)':'بريميرو (Primeiro)',
'F.A.P Women (القوات المسلحة والشرطة)':'القوات المسلحة (FAP)','MFM Queens Basketball Basketball (إم إف إم كوينز)':'إم إف إم كوينز (MFM)'}
EN_COUNTRY={'مصر':'Egypt','الكونغو الديمقراطية':'DR Congo','كوت ديفوار':"Cote d'Ivoire",'مالاوي':'Malawi','موزمبيق':'Mozambique','غينيا':'Guinea','كينيا':'Kenya','رواندا':'Rwanda','أنغولا':'Angola','أنجولا':'Angola','الكاميرون':'Cameroon','نيجيريا':'Nigeria'}
# country spellings already used on the team pages (same source: FIBA's Meet the Team articles)
from wbla_team_data import DATA as TDATA

SCHED=db.execute("""select m.id,m.match_date,m.match_time,m.group_id,m.status,m.score_a,m.score_b,m.is_walkover,
 ta.name_ar a,tb.name_ar b from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
 where m.tournament_id=? and m.status in ('scheduled','finished','cancelled') order by m.match_date,m.match_time,m.id""",(TID,)).fetchall()
def has_res(m):
    return m['status']=='finished' and m['score_a'] is not None and m['score_b'] is not None
def st_ar(m):
    return MS.state(m['status'], m['score_a'], m['score_b'], m['is_walkover'], m['match_date'], 'ar')['label']
def st_en(m):
    return MS.state(m['status'], m['score_a'], m['score_b'], m['is_walkover'], m['match_date'], 'en')['label']
UP=[m for m in SCHED if m['status']=='scheduled']
RES=[m for m in SCHED if m['status']!='scheduled'][::-1]
VEN=db.execute("select distinct v.name_ar from matches m join venues v on v.id=m.venue_id where m.tournament_id=?",(TID,)).fetchall()
VEN=VEN[0]['name_ar'] if VEN else ''
def ar_date(d):
    y,mo,dd=d.split('-'); return '%d ديسمبر %d'%(int(dd),int(y))
def en_date(d):
    y,mo,dd=d.split('-'); return '%d December %d'%(int(dd),int(y))
CSS='<style>.wb-h{background:#1B2A41;color:#fff;border-radius:14px;padding:18px 16px;margin:6px 0 14px}.wb-h h1{margin:0 0 6px;font-size:24px;line-height:1.35}.wb-h .sub{color:#FFF4E8;font-size:14px;opacity:.95}.wb-h .sub2{color:#FFF4E8;font-size:13px;opacity:.85;margin:0 0 4px}.wb-t{width:100%;border-collapse:collapse;font-size:14px}.wb-t th{background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf;padding:6px}.wb-t td{border:1px solid #f2d9bf;padding:6px}.tw{overflow-x:auto;overflow-y:hidden;max-width:100%;margin:0;-webkit-overflow-scrolling:touch}.wb-t{min-width:100%;margin:0}.wb-t th,.wb-t td{white-space:nowrap;word-break:normal;overflow-wrap:normal}.wb-t td.l{white-space:normal;word-break:normal;overflow-wrap:break-word;min-width:9em}.wb-g{display:flex;gap:10px;flex-wrap:wrap}.wb-g>div{flex:1 1 240px;border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;background:#FFF4E8}.wb-g h4{margin:0 0 6px;color:#1B2A41}.wb-note{background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px;color:#1B2A41;font-size:14px}a.wb-a{color:#E8590C;font-weight:700}</style>'
def team_slug(i): return 'wbla-team-%d.html'%i
tid_of={t['ar']:t['id'] for t in teams}
C_AR={t['ar']:TDATA[t['id']]['country_ar'] for t in teams}
C_EN={t['ar']:TDATA[t['id']]['country_en'] for t in teams}
# ---------- sources used by the history section ----------
HIST_URL = 'https://www.fiba.basketball/en/history/177-fiba-africa-womens-basketball-league'
MEDAL_URL = HIST_URL + '/medalcount'
RECORDS_URL = ('https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2025/news/'
               'records-set-in-the-wbla-2022-2024')
# FIBA's 2026 "Meet the team" posts, each pointing at our own club page instead of an external link
# (owner via Main 17 Dec 2026: no card may send the visitor off the site).
FIBA_TEAMS = [
    ('2026-12-07', 'al-ahly'), ('2026-12-07', 'fireball'), ('2026-12-06', 'ferroviario-maputo'),
    ('2026-12-06', 'kpa'), ('2026-12-05', 'mfm-queens'), ('2026-12-05', 'primeiro-de-agosto'),
    ('2026-12-04', 'cnss'), ('2026-12-04', 'reg'), ('2026-12-02', 'fba'),
    ('2026-12-02', 'bravehearts'), ('2026-12-01', 'apr'), ('2026-12-01', 'fap'),
]
try:
    _CLUBS = {c['slug']: c for c in json.load(io.open(os.path.join(R, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']}
except Exception:
    _CLUBS = {}

# every edition FIBA lists, with the competition's own name that season, host and winner
# (all taken from the FIBA edition page for that season; runner-up only where FIBA states it in words)
HIST = [
    ('2026', "Women's Basketball League Africa (WBLA)", 'Egypt', '', '', ''),
    ('2025', "Women's Basketball League Africa (WBLA)", 'Egypt', 'Al Ahly Sporting Club', 'Ferroviario Maputo', ''),
    ('2024', "Women's Basketball League Africa (WBLA)", 'Senegal', 'Ferroviario Maputo', 'Al Ahly Sporting Club', ''),
    ('2023', "FIBA Africa Women's Basketball League", 'Egypt', 'Sporting', 'KPA', '208720'),
    ('2022', 'FIBA Africa Champions Cup Women', 'Mozambique', 'Sporting', 'Costa do Sol', '208512'),
    ('2021', 'FIBA Africa Champions Cup Women', '', '', '', '208373'),
    ('2019', 'FIBA Africa Champions Cup Women', 'Egypt', 'Ferroviario Maputo', 'Inter Clube', '208165'),
    ('2018', "FIBA Africa Women's Champions Cup", 'Mozambique', 'Ferroviario Maputo', 'Inter Clube', '208069'),
    ('2017', 'FIBA Africa Champions Cup for Women', 'Angola', 'Clube Desportivo 1° de Agosto', 'Ferroviario Maputo', '10966'),
    ('2016', 'FIBA Africa Champions Cup for Women', '', 'Inter Clube', 'Ferroviario Maputo', '10178'),
    ('2015', 'FIBA Africa Champions Cup for Women', 'Angola', 'Clube Desportivo 1° de Agosto', 'Inter Clube', '9705'),
    ('2014', "FIBA Africa Cup for Women's Clubs", 'Tunisia', 'Inter Clube', 'Clube Desportivo 1° de Agosto', '9009'),
    ('2013', "FIBA Africa Cup for Women's Clubs", 'Morocco', 'Inter Clube', 'Clube Desportivo 1° de Agosto', '7747'),
    ('2012', 'FIBA Africa Champions Cup for Women', "Cote d'Ivoire", 'Liga Muçulmana', 'Inter Clube', '7100'),
    ('2011', 'FIBA Africa Champions Cup for Women', 'Nigeria', 'Inter Clube', 'First Bank Basketball Club', '6678'),
    ('2010', 'FIBA Africa Champions Cup for Women', 'Tunisia', 'Inter Clube', 'Desportivo de Maputo', '6264'),
    ('2009', 'FIBA Africa Champions Cup for Women', 'Benin', 'First Bank Basketball Club', 'Abidjan Basket Club', '5608'),
    ('2008', "FIBA Africa Cup for Women's Clubs", 'Kenya', 'Grupo Desportivo', 'Clube Desportivo 1° de Agosto', '3337'),
    ('2007', "FIBA Africa Cup for Women's Clubs", '', 'Grupo Desportivo', 'Clube Desportivo 1° de Agosto', '3312'),
    ('2006', "African Cup for Women's Champion Clubs", 'Gabon', 'Clube Desportivo 1° de Agosto', 'Ferroviario Maputo', '4124'),
    ('2005', "African Cup for Women's Champion Clubs", 'Mali', 'Djoliba AC', 'Clube Desportivo 1° de Agosto', '2935'),
    ('2003', "African Cup for Women's Champion Clubs", 'Mozambique', 'First Bank Basketball Club', 'Clube Desportivo 1° de Agosto', ''),
    ('2001', "African Cup for Women's Champion Clubs", "Cote d'Ivoire", 'Academica de Maputo', 'Clube Desportivo 1° de Agosto', ''),
    ('1993', "African Cup for Women's Champion Clubs", '', '', '', '2574'),
]
MEDALS = [
    ('Clube Desportivo 1\u00b0 de Agosto', 3, 5, 0, 10), ('Ferroviario Maputo', 3, 4, 3, 11),
    ('Inter Clube', 3, 3, 0, 15), ('Grupo Desportivo', 2, 0, 1, 4), ('Al Ahly Sporting Club', 1, 1, 1, 3),
    ('First Bank Basketball Club', 1, 0, 6, 14), ('Sporting', 1, 0, 0, 5), ('Djoliba AC', 1, 0, 0, 4),
    ('Abidjan Basket Club', 0, 1, 0, 7), ('Costa do Sol', 0, 1, 0, 1), ('APR WOMEN BBC', 0, 0, 2, 3),
]
CLUB_AR = {'Al Ahly Sporting Club': 'Al Ahly Sporting Club (الأهلي)',
           'Ferroviario Maputo': 'Ferroviario Maputo (فيروفياريو مابوتو)',
           'Clube Desportivo 1\u00b0 de Agosto': 'Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)',
           'Sporting': 'سبورتنج الإسكندرية (Sporting Alexandria)',
           'Inter Clube': 'إنتر كلوب (Interclube)', 'APR WOMEN BBC': 'APR WOMEN BBC (الجيش الرواندي)',
           'Grupo Desportivo': 'ديسبورتيفو دي مابوتو (Grupo Desportivo)',
           'Desportivo de Maputo': 'ديسبورتيفو دي مابوتو (Grupo Desportivo)',
           'First Bank Basketball Club': 'فيرست بانك (First Bank)',
           'Abidjan Basket Club': 'أبيدجان باسكت كلوب (Abidjan Basket Club)',
           'Costa do Sol': 'كوستا دو سول (Costa do Sol)',
           'KPA': 'KPA Women´s Basketball Team (هيئة الموانئ الكينية)',
           'Academica de Maputo': 'أكاديميكا دي مابوتو (Académica de Maputo)',
           'Liga Muçulmana': 'ليغا مسلمانا (Liga Muçulmana)',
           'Djoliba AC': 'جوليبا (Djoliba AC)'}
CLUB_EN = {'Al Ahly Sporting Club':'Al Ahly Sporting Club','Ferroviario Maputo':'Ferroviario Maputo',
           'Clube Desportivo 1\u00b0 de Agosto':'Clube Desportivo 1° de Agosto','APR WOMEN BBC':'APR',
           'Abidjan Basket Club':'Abidjan Basket Club','Desportivo de Maputo':'Desportivo de Maputo',
           'Grupo Desportivo':'Desportivo de Maputo','First Bank Basketball Club':'First Bank',
           'Costa do Sol':'Costa do Sol','KPA':'KPA','Inter Clube':'Interclube','Sporting':'Sporting Alexandria',
           'Academica de Maputo':'Académica de Maputo','Liga Muçulmana':'Liga Muçulmana','Djoliba AC':'Djoliba AC'}
CLUB_HREF_AR = {'Al Ahly Sporting Club (الأهلي)':'wbla-team-615.html',
  'Ferroviario Maputo (فيروفياريو مابوتو)':'wbla-team-619.html',
  'Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)':'wbla-team-624.html',
  'KPA Women´s Basketball Team (هيئة الموانئ الكينية)':'wbla-team-621.html',
  'سبورتنج الإسكندرية (Sporting Alexandria)':'club-c33.html'}
CLUB_HREF_EN = {'Al Ahly Sporting Club':'wbla-team-615.html','Ferroviario Maputo':'wbla-team-619.html',
  'Clube Desportivo 1° de Agosto':'wbla-team-624.html','KPA':'wbla-team-621.html','Sporting Alexandria':'club-alex-sporting.html'}
def club_cell_en(c):
    if not c: return ''
    lab = CLUB_EN.get(c, c)
    h = CLUB_HREF_EN.get(lab)
    return ('<a class="wb-a" href="%s">%s</a>'%(h,E(lab))) if h else E(lab)
HOST_AR = {'Egypt': 'مصر', 'Senegal': 'السنغال', 'Mozambique': 'موزمبيق', 'Angola': 'أنجولا',
           'Tunisia': 'تونس', 'Morocco': 'المغرب', "Cote d'Ivoire": 'كوت ديفوار', 'Benin': 'بنين',
           'Kenya': 'كينيا', 'Gabon': 'الجابون', 'Mali': 'مالي', 'Nigeria': 'نيجيريا'}

def ar_day(iso):
    if not iso: return ''
    y, m, d = iso.split('-')
    months = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    return '%d %s %d' % (int(d), months[int(m) - 1], int(y))
def en_day(iso):
    if not iso: return ''
    y, m, d = iso.split('-')
    months = ['January','February','March','April','May','June','July','August','September','October','November','December']
    return '%d %s %d' % (int(d), months[int(m) - 1], int(y))

def page_h1(path):
    """headline shown on the page: its h1, or the <title> when the page has no h1"""
    try:
        h = open(path, encoding='utf-8').read()
    except Exception:
        return ''
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if m:
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip()
        if t: return t
    m = re.search(r'<title>(.*?)</title>', h, re.S)
    if not m: return ''
    t = html.unescape(m.group(1)).strip()
    for suf in (' | Egy Basketball', '| Egy Basketball'):
        if t.endswith(suf): t = t[:-len(suf)].strip()
    return t

# our own published WBLA stories, newest first
OUR_NEWS = []
try:
    for r in db.execute("""select slug,published_on from news where status='published'
                           and (slug like '%wbla%' or title_ar like '%WBLA%' or title_ar like '%إفريقيا%')
                           order by published_on desc, slug desc"""):
        OUR_NEWS.append((r['slug'], r['published_on'] or ''))
except Exception as ex:
    print('news lookup skipped:', ex)
if 'wbla-2026-ahly-women-signings' not in [s for s, _d in OUR_NEWS] and \
        os.path.exists(R + 'p/news-wbla-2026-ahly-women-signings.html'):
    OUR_NEWS.append(('wbla-2026-ahly-women-signings', '2026-12-05'))
OUR_NEWS.sort(key=lambda x: x[1], reverse=True)
OURS = []
for sl, dt in OUR_NEWS:
    ta = page_h1(R + 'p/news-%s.html' % sl)
    en_path = R + 'en/p/en-news-%s.html' % sl
    has_en = os.path.exists(en_path)
    te = page_h1(en_path) if has_en else ''
    OURS.append(dict(slug=sl, date=dt, ar=ta, en=te or ta, has_en=has_en))
_T115 = set(r[0] for r in db.execute("select id from matches where tournament_id=?", (TID,)))
# code map (AHL/CNSS/... per club) so a result story can be pointed at its own match page
_CTID = {c['code'].upper(): c['team_id'] for c in _CLUBS.values() if c.get('code')}
_PAIRS = {}
for _r in db.execute("select id,match_date,team_a_id a,team_b_id b from matches where tournament_id=? and team_a_id is not null and team_b_id is not null", (TID,)):
    _ca = [k for k, v in _CTID.items() if v == _r['a']]
    _cb = [k for k, v in _CTID.items() if v == _r['b']]
    if _ca and _cb:
        _PAIRS.setdefault((_r['match_date'], frozenset(_ca + _cb)), _r['id'])
for _it in OURS:
    _mid = None
    _fp = R + 'p/news-%s.html' % _it['slug']
    if os.path.exists(_fp):
        for _c in re.findall(r'm-(\d+)\.html', io.open(_fp, encoding='utf-8').read()):
            if int(_c) in _T115:
                _mid = int(_c); break
    if not _mid:
        _m = re.match(r'wbla-(.+)-(\d{4}-\d{2}-\d{2})$', _it['slug'])
        if _m:
            _codes = frozenset(x.upper() for x in _m.group(1).split('-') if x.upper() in _CTID)
            if len(_codes) == 2:
                _mid = _PAIRS.get((_m.group(2), _codes))
    _it['mid'] = _mid

HUB_CSS = ('.wb-grid{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:16px;align-items:start;margin:10px 0 16px}'
 '.wb-cg{min-width:0;overflow:hidden}.wb-cm{min-width:0}.wb-cm .wb-mn{font-size:14px}'
 '.stt{width:100%;table-layout:fixed;border-collapse:collapse;font-size:11px;line-height:1.3;background:#fff}'
 '.stt th{background:#1B2A41;color:#fff;padding:3px 2px;font-weight:700;font-size:10px;white-space:nowrap}'
 '.stt td{border-bottom:1px solid #f2d9bf;padding:2px 3px;text-align:center}'
 '.stt td.t{text-align:right;font-weight:700;word-break:break-word}.stt td.pt{font-weight:700;color:#E8590C}'
 '.stt a{color:#1B2A41;text-decoration:none}'
 '.wb-stand{margin:0}.wb-stand h4{margin:0 0 4px;color:#1B2A41;font-size:13px;font-weight:700}'
 '.wb-mrow{display:flex;flex-direction:column;gap:8px;padding:0}'
 '.wb-hint{display:none;font-size:12px;color:#8a6d3b;margin:0 0 6px}'
 '.wb-m{display:block;width:auto;border:1px solid #f2d9bf;border-radius:10px;'
 'padding:8px 6px;text-decoration:none;color:#1B2A41;background:#fff}.wb-m:hover{background:#FFF4E8}'
 '.wb-mt{display:block;font-size:11px;color:#8a6d3b;line-height:1.4}'
 '.wb-mn{display:block;font-weight:700;font-size:13px;line-height:1.45;word-break:break-word}'
 '.wb-mg{display:inline-block;background:#1B2A41;color:#fff;border-radius:6px;padding:0 5px;font-size:11px;margin:3px 0}'
 '.wb-news{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0 14px}'
 '.wb-news a{display:block;border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;text-decoration:none;color:#1B2A41;font-weight:700;font-size:14px}'
 '.wb-news a:hover{background:#FFF4E8}.wb-nd{display:block;font-size:12px;color:#8a6d3b;font-weight:400;margin-top:3px}' '.wb-news .wb-np{display:block;border:1px dashed #e2cbb0;border-radius:10px;padding:8px 10px;color:#1B2A41;font-weight:700;font-size:14px;background:#fffdfa}'
 '.wb-h4{margin:14px 0 6px;color:#1B2A41;font-size:16px}'
 '@media(max-width:820px){.wb-grid{grid-template-columns:1fr}'
 '.wb-cg,.wb-cm{grid-column:1!important;grid-row:auto!important}.wb-cg{order:1}.wb-cm{order:2}'
 '.wb-m{flex:0 0 62%}.wb-hint{display:block}.wb-news{grid-template-columns:1fr}}')
HUB_CARD_CSS = ('<style>'
 '.wb-grid{grid-template-columns:minmax(0,1fr) 340px}@media(max-width:820px){.wb-grid{grid-template-columns:1fr}}'
 '.wb-m{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:2px 8px;padding:8px 10px}'
 '.wb-mt{order:1;white-space:nowrap}.wb-mg{order:2;margin:0}'
 '.stt td.t .tcn{font-size:9px;color:#8a6d3b;font-weight:400;white-space:normal;word-break:normal}'
 '.wb-cn{font-size:10px;color:#8a6d3b;font-weight:400;white-space:nowrap}'
 '.wb-cm h2{padding:0}'
 '.wb-cm h2 a.wb-h3a{display:block;padding:6px 10px;color:#fff;text-decoration:none;border-radius:8px}'
 '.wb-cm h2 a.wb-h3a:hover,.wb-cm h2 a.wb-h3a:active{background:#2c4a6b}'
 '.wb-cm h2 a.wb-h3a .wb-h3ar{color:#FFF4E8;opacity:.85;font-weight:400}'
 '.wb-mn{order:3;flex:0 0 100%;margin-top:4px}'
 '</style>')
HUB_CARD_CSS_EN = HUB_CARD_CSS.replace('.wb-grid{grid-template-columns:minmax(0,1fr) 340px}',
                                      '.wb-grid{grid-template-columns:340px minmax(0,1fr)}')
CSS = CSS.replace('</style>', HUB_CSS + '.wb-cg{grid-column:2;grid-row:1}.wb-cm{grid-column:1;grid-row:1}</style>')
CSS_EN = CSS.replace('.wb-cg{grid-column:2;grid-row:1}.wb-cm{grid-column:1;grid-row:1}',
                     '.wb-cg{grid-column:1;grid-row:1}.wb-cm{grid-column:2;grid-row:1}')
CSS_EN = CSS_EN.replace('grid-template-columns:minmax(0,1fr) 320px', 'grid-template-columns:320px minmax(0,1fr)')
CSS_EN = CSS_EN.replace('.wb-gc ul{margin:0;padding:0 18px 0 0;list-style:disc}','.wb-gc ul{margin:0;padding:0 0 0 18px;list-style:disc}')

def group_table(gid):
    """table from the stored results: win 2 pts, loss 1 pt, then point difference, then points scored"""
    rows = {}
    for t in teams:
        if t['gid'] != gid: continue
        rows[t['id']] = dict(id=t['id'], ar=t['ar'], en=EN_NAME.get(t['ar'], t['ar']), p=0, w=0, l=0, pf=0, pa=0,
                             car=TDATA[t['id']]['country_ar'], cen=TDATA[t['id']]['country_en'])
    walk_loss = set()
    _wd0 = {r[0] for r in db.execute("select team_id from standings where group_id=? and coalesce(withdrawn,0)=1", (gid,))}
    for m in db.execute("""select team_a_id a, team_b_id b, score_a sa, score_b sb, is_walkover wo from matches
                           where group_id=? and status='finished'
                             and score_a is not null and score_b is not null""", (gid,)):
        if m['a'] in _wd0 or m['b'] in _wd0:   # FIBA voids a withdrawn team's games; the table must match the official standings
            continue
        A, B = rows.get(m['a']), rows.get(m['b'])
        if not A or not B: continue
        A['p'] += 1; B['p'] += 1
        A['pf'] += m['sa']; A['pa'] += m['sb']
        B['pf'] += m['sb']; B['pa'] += m['sa']
        if m['sa'] > m['sb']: A['w'] += 1; B['l'] += 1; walk_loss.add(B['id'] if m['wo'] else None)
        else: B['w'] += 1; A['l'] += 1; walk_loss.add(A['id'] if m['wo'] else None)
    _wd = {r[0] for r in db.execute("select team_id from standings where group_id=? and coalesce(withdrawn,0)=1", (gid,))}
    out = list(rows.values())
    for r in out:
        r['wd'] = r['id'] in _wd
        # FIBA scores a forfeit loss 0 points, so the loser of a walkover does not get the loss point
        r['pts'] = r['w'] * 2 + (r['l'] - (1 if r['id'] in walk_loss else 0))
        r['diff'] = r['pf'] - r['pa']
    out.sort(key=lambda r: (r.get('wd', False), -r['pts'], -r['diff'], -r['pf'], r['id']))
    return out
GROUP_TABLES = [(gid, gn, group_table(gid)) for gid, gn in GROUPS]

FIRST = UP[:6]

b=['<div dir="rtl" style="text-align:right;max-width:1000px;margin:0 auto">',CSS,HUB_CARD_CSS]
b.append('<div class="wb-h"><h1>WBLA 2026</h1><div class="sub2">بطولة إفريقيا للأندية لكرة السلة سيدات 2026</div><div class="sub">القاهرة، مصر · ١١ – ٢٠ ديسمبر ٢٠٢٦ · الأهلي المستضيف وحامل لقب 2025 · ١٢ فريق</div></div>')
# owner's own intro (via Main, 17 Dec 2026): published verbatim, not edited or summarised
INTRO_AR = (
 '<h2 style="font-size:22px;color:#1B2A41;margin:14px 0 8px">بطولة إفريقيا للأندية لكرة السلة للسيدات 2026 – WBLA</h2>'
 "<p>تتواصل في القاهرة منافسات بطولة إفريقيا للأندية لكرة السلة للسيدات (Women's Basketball League Africa – WBLA) خلال الفترة من 11 إلى 20 ديسمبر 2026، بمشاركة 12 ناديًا من مختلف أنحاء القارة الإفريقية، في واحدة من أبرز مسابقات كرة السلة النسائية على مستوى الأندية في إفريقيا.</p>"
 '<p>ويستضيف النادي الأهلي المصري منافسات النسخة الحالية، بصفته حامل لقب البطولة في نسخة 2025، وسط منافسة بين الأندية المشاركة على اللقب الإفريقي.</p>'
 '<p>وتشهد البطولة مواجهات قوية بين ممثلي مدارس كرة السلة المختلفة في القارة، وتوفر فرصة لمتابعة أبرز الأندية واللاعبات في منافسات تمتد على مدار أيام البطولة، وصولًا إلى تحديد بطل إفريقيا للأندية للسيدات لعام 2026.</p>'
 '<p>ومن خلال هذه الصفحة، يقدم Egy Basketball تغطية متجددة لبطولة WBLA 2026، تشمل جدول المباريات، والنتائج النهائية، ومواعيد المواجهات، ومتابعة مشوار الأهلي المصري، إلى جانب نتائج بقية الفرق المشاركة.</p>'
 '<h3 style="font-size:19px;color:#1B2A41;margin:18px 0 6px">مباريات ونتائج بطولة إفريقيا للأندية للسيدات 2026</h3>'
 '<p>تابعوا جدول مباريات بطولة إفريقيا للأندية للسيدات، ونتائج المواجهات التي أُقيمت، مع تحديث بيانات المباريات فور تسجيل النتائج الرسمية.</p>'
 '<h3 style="font-size:19px;color:#1B2A41;margin:18px 0 6px">الأهلي المصري في بطولة WBLA 2026</h3>'
 '<p>يشارك الأهلي المصري في البطولة بصفته ممثل مصر ومستضيف المنافسات، ويدخل النسخة الحالية بصفته حامل لقب 2025، في محاولة للاحتفاظ باللقب الإفريقي أمام أندية القارة.</p>'
 '<p>تابعوا نتائج الأهلي ومبارياته وأبرز محطات مشواره في البطولة من خلال صفحات المباريات المرتبطة بهذه الصفحة.</p>'
 '<h3 style="font-size:19px;color:#1B2A41;margin:18px 0 6px">متابعة بطولة إفريقيا لكرة السلة للسيدات</h3>'
 '<p>تستمر تغطية Egy Basketball لمنافسات البطولة حتى ختامها في 20 ديسمبر 2026، مع متابعة النتائج والمواجهات وتطور المنافسة على اللقب.</p>'
)
b.append(INTRO_AR)
b.append('<div class="wb-grid">')
b.append('<div class="wb-cg"><h2>الترتيب</h2>')
for gid,gn,rows in GROUP_TABLES:
    b.append('<div class="wb-stand"><h3>المجموعة %s</h3><table class="stt"><colgroup><col style="width:20px"><col><col style="width:34px"><col style="width:34px"><col style="width:34px"><col style="width:46px"></colgroup><thead><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>النقاط</th></tr></thead><tbody>'%LETTER[gid])
    _i=0
    for r in rows:
        if r.get('wd'):
            b.append('<tr style="opacity:.65"><td>—</td><td class="t"><a href="%s">%s</a> <small>(منسحب)</small></td><td>%d</td><td>%d</td><td>%d</td><td class="pt">%d</td></tr>'
                     %(team_slug(r['id']),E(SHORT_AR.get(r['ar'],r['ar'])),r['p'],r['w'],r['l'],r['pts']))
            continue
        _i+=1
        b.append('<tr><td>%d</td><td class="t"><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%d</td><td class="pt">%d</td></tr>'
                 %(_i,team_slug(r['id']),E(SHORT_AR.get(r['ar'],r['ar'])),r['p'],r['w'],r['l'],r['pts']))
    if any(r.get('wd') for r in rows):
        b.append('</tbody></table><p style="font-size:12px;color:#8a6d3b;margin:2px 0 0">الفريق المنسحب مش بياخد مركز في الترتيب. مباراته الافتتاحية سُجلت فورفيت ٢٠–٠ حسب بيان فيبا، وباقي مبارياته اتلغت.</p></div>')
    else:
        b.append('</tbody></table></div>')
b.append('</div>')
b.append('<div class="wb-cm"><h2><a class="wb-h3a" href="wbla-2026-matches.html">المباريات <span class="wb-h3ar">←</span></a></h2><div class="wb-mrow">')
for m in FIRST:
    b.append('<a class="wb-m" href="wbla-match-%d.html"><span class="wb-mt">%s · %s · القاهرة</span><span class="wb-mg">%s</span><span class="wb-mn">%s <span class="wb-cn">· %s</span> <b>×</b> %s <span class="wb-cn">· %s</span></span></a>'
             %(m['id'],ar_date(m['match_date']),m['match_time'],glab_ar(m),E(m['a']),E(C_AR.get(m['a'],'')),E(m['b']),E(C_AR.get(m['b'],''))))
b.append('</div>')
b.append('</div></div>')
# news: our own stories first, then FIBA's official feed
b.append('<h2>الأخبار</h2>')
b.append('<div class="wb-news">')
for it in OURS:
    if it.get('mid'):
        b.append('<a href="m-%d.html"><span class="wb-nt">%s</span><span class="wb-nd">%s · صفحة الماتش</span></a>'%(it['mid'],E(it['ar']),ar_day(it['date'])))
    else:
        b.append('<span class="wb-np"><span class="wb-nt">%s</span><span class="wb-nd">%s</span></span>'%(E(it['ar']),ar_day(it['date'])))
b.append('</div>')
b.append('<h3 class="wb-h4">ملفات الأندية</h3><div class="wb-news">')
for dt,sl in FIBA_TEAMS:
    if sl not in _CLUBS:
        continue
    b.append('<a href="wbla-club-%s.html"><span class="wb-nt">تعرّف على فريق %s</span><span class="wb-nd">%s · ملف النادي</span></a>'%(sl,E(_CLUBS[sl]['ar']),ar_day(dt)))
b.append('</div>')
hb=[]
# tournament history
hb.append('<h2>النسخ السابقة</h2>')
def club_cell(c):
    if not c: return ''
    if c not in CLUB_AR: return '<span dir="ltr">%s</span>' % E(c)
    lab = CLUB_AR[c]; h = CLUB_HREF_AR.get(lab)
    return ('<a class="wb-a" href="%s">%s</a>'%(h,E(lab))) if h else E(lab)
hb.append('<div class="tw"><table class="wb-t"><thead><tr><th>الموسم</th><th>اسم البطولة وقتها</th><th>المستضيف</th><th>البطل</th><th>الوصيف</th></tr></thead><tbody>')
for yr,name,host,win,run,eid in HIST:
    nm = '<span dir="ltr">%s</span>'%E(name) if not name.startswith('Women') else E(name)
    url = '%s/%s'%(HIST_URL,eid) if eid else ''
    yc = '<a class="wb-a" href="%s">%s</a>'%(url,yr) if url else yr
    hb.append('<tr><td>%s</td><td class="l">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(yc,nm,E(HOST_AR.get(host,host)),club_cell(win),club_cell(run)))
hb.append('</tbody></table></div>')
hb.append('<h3 class="wb-h4">الأكثر تتويجًا</h3><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th><th>ذهبية</th><th>فضية</th><th>برونزية</th><th>مشاركات</th></tr></thead><tbody>')
for i,(c,g,s,br,p) in enumerate(MEDALS,1):
    cn = club_cell(c)
    hb.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'%(i,cn,g,s,br,p))
hb.append('</tbody></table></div>')
hb.append('<ul>'
 '<li>البطولة اتنقلت بين أسماء مختلفة: من «African Cup for Women\'s Champion Clubs» في 2005-2006، لـ«FIBA Africa Cup for Women\'s Clubs» و«FIBA Africa Champions Cup for Women»، وبعدين «FIBA Africa Champions Cup Women»، ولحد اسم WBLA الحالي. عمود «اسم البطولة وقتها» فوق من صفحة فيبا لكل نسخة.</li>'
 '<li>فيبا بتقول إن جائحة كورونا وقّفت البطولة في 2020 و2021، ونسخة 2022 في مابوتو كانت أول نسخة بعد الجائحة.</li>'
 '<li>نسخة 2022 كانت النسخة 26، وكسبها سبورتنج الإسكندرية لأول مرة، وجاء بعده كوستا دو سول وفييروفياريو.</li>'
 '<li>من 2023 الاسم اتغيّر لـ«Women\'s Basketball League Africa (WBLA)»، واستضافت الإسكندرية النسخة، وكسبها سبورتنج للمرة التانية.</li>'
 '<li>نسخة 2024 في داكار بسنغال شارك فيها 12 فريق من 8 دول، وكسب Ferroviario Maputo (فيروفياريو مابوتو) النهائي على Al Ahly Sporting Club (الأهلي) 81-72.</li>'
 '<li>نسخة 2025 في القاهرة كسبها الأهلي.</li>'
 '</ul>')
hb.append('<p style="font-size:13px;color:#555">المصادر: <a class="wb-a" href="%s">سجل نسخ البطولة على فيبا</a> · <a class="wb-a" href="%s">جدول الميداليات</a> · <a class="wb-a" href="%s">أرقام نسخ 2022-2024</a>.</p>'%(HIST_URL,MEDAL_URL,RECORDS_URL))
b.append('<p><a class="wb-a" href="wbla-history.html">تاريخ البطولة وأكثر الأندية تتويجًا</a></p>')
b.append('<h2>النظام</h2><ul><li>الفرق الـ١٢ موزعة على ثلاث مجموعات، كل مجموعة أربعة فرق.</li><li>كل مجموعة تُلعب بدوري من دور واحد (كل فريق يلعب مع الباقي مرة واحدة).</li><li>يتأهل الأول والثاني من كل مجموعة، وأفضل فريقين من أصحاب المركز الثالث حسب فارق النقاط، إلى ربع النهائي.</li><li>الفرق الأربعة الخارجة تلعب مباريات تصنيف لتحديد المراكز من التاسع إلى الثاني عشر.</li><li>الفائزون في ربع النهائي إلى نصف النهائي، والخاسرون يلعبون تصفية المراكز من الخامس إلى الثامن.</li><li>الفائزان في نصف النهائي يلعبان النهائي، والخاسران مباراة تحديد المركز الثالث.</li><li>ترتيب الفرق: فرق المركز الأول تُرتّب من ١ إلى ٣ حسب الانتصارات وفارق النقاط، وفرق المركز الثاني من ٤ إلى ٦، وأفضل فريقين من أصحاب المركز الثالث من ٧ إلى ٨.</li></ul>')
b.append('<h2>الأدوار</h2><div class="tw"><table class="wb-t"><thead><tr><th>الدور</th><th>التاريخ</th></tr></thead><tbody>'
 '<tr><td>مباريات تصنيف المراكز ٩-١٢</td><td>١٧ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>ربع النهائي</td><td>١٨ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>تصفية المراكز ٥-٨</td><td>١٩ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>نصف النهائي</td><td>١٩ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>تصفية المراكز ٧-٨ والمراكز ٥-٦</td><td>٢٠ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>مباراة المركز الثالث</td><td>٢٠ ديسمبر ٢٠٢٦</td></tr>'
 '<tr><td>النهائي</td><td>٢٠ ديسمبر ٢٠٢٦</td></tr>'
 '</tbody></table></div>')
b.append('<h2>الفرق</h2><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th><th>البلد</th><th>المجموعة</th></tr></thead><tbody>')
for i,tm in enumerate(sorted(teams,key=lambda x:(x['letter'],x['ar'])),1):
    b.append('<tr><td>%d</td><td><a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(i,team_slug(tm['id']),E(tm['ar']),E(tm['country']),tm['letter']))
b.append('</tbody></table></div>')
b.append('<h2>جدول المباريات والنتائج</h2>')
if VEN: b.append('<p style="font-size:14px;color:#1B2A41">الملعب: %s · التوقيت: القاهرة</p>'%E(VEN))
b.append('<h3 style="color:#E8590C">المباريات القادمة</h3>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>التاريخ</th><th>الوقت</th><th>المجموعة</th><th>المباراة</th></tr></thead><tbody>')
for m in UP:
    b.append('<tr><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a></td><td>%s</td><td><a class="wb-a" href="%s">%s</a> × <a class="wb-a" href="%s">%s</a></td></tr>'%(ar_date(m['match_date']),m['id'],m['match_time'],glab_ar(m),team_slug(tid_of[m['a']]),E(m['a']),team_slug(tid_of[m['b']]),E(m['b'])))
if not UP:
    b.append('<tr><td colspan="4">مفيش مباريات معلنة.</td></tr>')
b.append('</tbody></table></div>')
b.append('<h3>نتائج دور المجموعات (من الأحدث للأقدم)</h3>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>التاريخ</th><th>الوقت</th><th>المجموعة</th><th>المباراة</th><th>النتيجة</th><th>الحالة</th></tr></thead><tbody>')
for m in RES:
    _sc = ('<b dir="ltr">%d - %d</b>'%(m['score_a'],m['score_b'])) if has_res(m) else '—'
    b.append('<tr><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a></td><td>%s</td><td><a class="wb-a" href="%s">%s</a> × <a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(ar_date(m['match_date']),m['id'],m['match_time'],glab_ar(m),team_slug(tid_of[m['a']]),E(m['a']),team_slug(tid_of[m['b']]),E(m['b']),_sc,st_ar(m)))
b.append('</tbody></table></div>')
b.append('<p style="font-size:13px;color:#555">المصدر: صفحات فيبا الرسمية لبطولة WBLA 2026 (نظام البطولة وقائمة الفرق الـ١٢).</p></div>')
BODY_AR=''.join(b)

e=['<div dir="ltr" style="text-align:left">',CSS_EN,HUB_CARD_CSS_EN]
e.append('<div class="wb-h"><h1>WBLA 2026</h1><div class="sub2">FIBA Women\'s Basketball League Africa 2026</div><div class="sub">Cairo, Egypt · 11-20 December 2026 · Al Ahly Sporting Club host and 2025 champion · 12 teams</div></div>')
e.append('<p>The FIBA Women\'s Basketball League Africa 2026 is played in Cairo from 11 to 20 December 2026 with 12 clubs: two automatically qualified teams (the defending champion and the host) and ten teams from the zone qualifiers. Al Ahly Sporting Club of Egypt are the host club and the 2025 champions.</p>')
e.append('<div class="wb-grid">')
e.append('<div class="wb-cg"><h2>Standings</h2>')
for gid,gn,rows in GROUP_TABLES:
    e.append('<div class="wb-stand"><h3>Group %s</h3><table class="stt"><colgroup><col style="width:20px"><col><col style="width:34px"><col style="width:34px"><col style="width:34px"><col style="width:46px"></colgroup><thead><tr><th>#</th><th>Team</th><th>P</th><th>W</th><th>L</th><th>Pts</th></tr></thead><tbody>'%LETTER[gid])
    _i=0
    for r in rows:
        if r.get('wd'):
            e.append('<tr style="opacity:.65"><td>—</td><td class="t"><a href="%s">%s</a> <small>(withdrawn)</small></td><td>%d</td><td>%d</td><td>%d</td><td class="pt">%d</td></tr>'
                     %(team_slug(r['id']),E(r['en']),r['p'],r['w'],r['l'],r['pts']))
            continue
        _i+=1
        e.append('<tr><td>%d</td><td class="t"><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%d</td><td class="pt">%d</td></tr>'
                 %(_i,team_slug(r['id']),E(r['en']),r['p'],r['w'],r['l'],r['pts']))
    if any(r.get('wd') for r in rows):
        e.append('</tbody></table><p style="font-size:12px;color:#8a6d3b;margin:2px 0 0">The withdrawn team takes no place in the standings. Its opening game was recorded as a 20-0 forfeit per FIBA; its remaining games were cancelled.</p></div>')
    else:
        e.append('</tbody></table></div>')
e.append('</div>')
e.append('<div class="wb-cm"><h2><a class="wb-h3a" href="wbla-2026-matches.html">Matches <span class="wb-h3ar">→</span></a></h2><div class="wb-mrow">')
for m in FIRST:
    e.append('<a class="wb-m" href="wbla-match-%d.html"><span class="wb-mt">%s · %s · Cairo</span><span class="wb-mg">%s</span><span class="wb-mn">%s <span class="wb-cn">· %s</span> <b>vs</b> %s <span class="wb-cn">· %s</span></span></a>'
             %(m['id'],en_date(m['match_date']),m['match_time'],glab_en(m),E(EN_NAME.get(m['a'],m['a'])),E(C_EN.get(m['a'],'')),E(EN_NAME.get(m['b'],m['b'])),E(C_EN.get(m['b'],''))))
e.append('</div>')
e.append('</div></div>')
e.append('<h2>News</h2><div class="wb-news">')
for it in OURS:
    if it.get('mid'):
        e.append('<a href="m-%d.html"><span class="wb-nt">%s</span><span class="wb-nd">%s · match page</span></a>'%(it['mid'],E(it['en']),en_day(it['date'])))
    else:
        e.append('<span class="wb-np"><span class="wb-nt">%s</span><span class="wb-nd">%s</span></span>'%(E(it['en']),en_day(it['date'])))
e.append('</div>')
e.append('<h3 class="wb-h4">Club profiles</h3><div class="wb-news">')
for dt,sl in FIBA_TEAMS:
    if sl not in _CLUBS:
        continue
    e.append('<a href="wbla-club-%s.html"><span class="wb-nt">Meet the team: %s</span><span class="wb-nd">%s · club profile</span></a>'%(sl,E(_CLUBS[sl]['en']),en_day(dt)))
e.append('</div>')
he=[]
he.append('<h2>Past editions</h2>')
he.append('<div class="tw"><table class="wb-t"><thead><tr><th>Season</th><th>Competition name that season</th><th>Host</th><th>Winner</th><th>Runner-up</th></tr></thead><tbody>')
for yr,name,host,win,run,eid in HIST:
    url = '%s/%s'%(HIST_URL,eid) if eid else ''
    yc = '<a class="wb-a" href="%s">%s</a>'%(url,yr) if url else yr
    he.append('<tr><td>%s</td><td class="l">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(yc,E(name),E(host),club_cell_en(win),club_cell_en(run)))
he.append('</tbody></table></div>')
he.append('<h3 class="wb-h4">Most decorated</h3><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Club</th><th>Gold</th><th>Silver</th><th>Bronze</th><th>Played</th></tr></thead><tbody>')
for i,(c,g,s,br,p) in enumerate(MEDALS,1):
    he.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'%(i,club_cell_en(c),g,s,br,p))
he.append('</tbody></table></div>')
he.append('<ul>'
 '<li>The competition has carried several names: African Cup for Women\'s Champion Clubs in 2005-2006, then FIBA Africa Cup for Women\'s Clubs and FIBA Africa Champions Cup for Women, later FIBA Africa Champions Cup Women, up to today\'s Women\'s Basketball League Africa (WBLA). The name in each row above is the one FIBA uses on that season\'s page.</li>'
 '<li>FIBA states that the COVID-19 pandemic stalled the event in 2020 and 2021, and that the 2022 edition in Maputo was the first one after the pandemic.</li>'
 '<li>The 2022 edition was the 26th, and Sporting Alexandria won their first title, with Costa do Sol and Ferroviario Maputo second and third.</li>'
 '<li>From 2023 the competition was rebranded as the Women\'s Basketball League Africa (WBLA); Alexandria hosted that edition and Sporting won it again.</li>'
 '<li>The 2024 edition in Dakar, Senegal, had 12 teams from 8 countries, and Ferroviario Maputo beat Al Ahly Sporting Club 81-72 in the final.</li>'
 '<li>The 2025 edition in Cairo was won by Al Ahly Sporting Club.</li>'
 '</ul>')
he.append('<p style="font-size:13px;color:#555">Sources: <a class="wb-a" href="%s">FIBA editions record</a> · <a class="wb-a" href="%s">medal count</a> · <a class="wb-a" href="%s">records of the 2022-2024 editions</a>.</p>'%(HIST_URL,MEDAL_URL,RECORDS_URL))
e.append('<p><a class="wb-a" href="wbla-history.html">Tournament history and the most decorated clubs</a></p>')
e.append('<h2>Format</h2><ul><li>The twelve clubs are divided into three groups of four teams each.</li><li>Each group is played in a single round-robin format.</li><li>The teams ranked 1st and 2nd in each group and the two best 3rd-placed teams on point differential qualify for the quarter-finals.</li><li>The four eliminated teams play classification games for 9th-12th place.</li><li>The four quarter-final winners reach the semi-finals; the four losers play classification games for 5th-8th place.</li><li>The two semi-final winners play the final; the two losers play for 3rd place.</li><li>Ranking: group winners 1st-3rd by wins and point differential, second-placed teams 4th-6th, and the two best third-placed teams 7th-8th.</li></ul>')
e.append('<h2>Knockout</h2><div class="tw"><table class="wb-t"><thead><tr><th>Round</th><th>Date</th></tr></thead><tbody>'
 '<tr><td>Classification games, 9th-12th place</td><td>17 December 2026</td></tr>'
 '<tr><td>Quarter-finals</td><td>18 December 2026</td></tr>'
 '<tr><td>Classification games, 5th-8th place</td><td>19 December 2026</td></tr>'
 '<tr><td>Semi-finals</td><td>19 December 2026</td></tr>'
 '<tr><td>Classification games, 7th-8th and 5th-6th place</td><td>20 December 2026</td></tr>'
 '<tr><td>Third-place game</td><td>20 December 2026</td></tr>'
 '<tr><td>Final</td><td>20 December 2026</td></tr>'
 '</tbody></table></div>')
e.append('<h2>Teams</h2><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Team</th><th>Country</th><th>Group</th></tr></thead><tbody>')
for i,tm in enumerate(sorted(teams,key=lambda x:(x['letter'],EN_NAME.get(x['ar'],x['ar']))),1):
    e.append('<tr><td>%d</td><td><a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(i,team_slug(tm['id']),E(EN_NAME.get(tm['ar'],tm['ar'])),E(tm.get('country_en') or EN_COUNTRY.get(tm['country'],tm['country'])),tm['letter']))
e.append('</tbody></table></div>')
e.append('<h2>Schedule and results</h2>')
if VEN: e.append('<p style="font-size:14px;color:#1B2A41">Venue: %s · Times are Cairo local</p>'%E(VEN))
e.append('<h3 style="color:#E8590C">Upcoming matches</h3>')
e.append('<div class="tw"><table class="wb-t"><thead><tr><th>Date</th><th>Time</th><th>Group</th><th>Game</th><th>Status</th></tr></thead><tbody>')
for m in UP:
    e.append('<tr><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a></td><td>%s</td><td><a class="wb-a" href="%s">%s</a> vs <a class="wb-a" href="%s">%s</a></td></tr>'%(en_date(m['match_date']),m['id'],m['match_time'],glab_en(m),team_slug(tid_of[m['a']]),E(EN_NAME.get(m['a'],m['a'])),team_slug(tid_of[m['b']]),E(EN_NAME.get(m['b'],m['b']))))
if not UP:
    e.append('<tr><td colspan="4">No matches announced.</td></tr>')
e.append('</tbody></table></div>')
e.append('<h3>Group phase results (newest first)</h3>')
e.append('<div class="tw"><table class="wb-t"><thead><tr><th>Date</th><th>Time</th><th>Group</th><th>Game</th><th>Score</th><th>Status</th></tr></thead><tbody>')
for m in RES:
    _sc = ('<b dir="ltr">%d - %d</b>'%(m['score_a'],m['score_b'])) if has_res(m) else '—'
    e.append('<tr><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a></td><td>%s</td><td><a class="wb-a" href="%s">%s</a> vs <a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(en_date(m['match_date']),m['id'],m['match_time'],glab_en(m),team_slug(tid_of[m['a']]),E(EN_NAME.get(m['a'],m['a'])),team_slug(tid_of[m['b']]),E(EN_NAME.get(m['b'],m['b'])),_sc,st_en(m)))
e.append('</tbody></table></div>')
e.append('<p style="font-size:13px;color:#555">Source: official FIBA WBLA 2026 pages (competition system and the 12-team line-up).</p></div>')
BODY_EN=''.join(e)
def shell(src,dst,body,title,desc,canon,en_href,ar_href,ld=''):
    s=open(src,encoding='utf-8').read()
    a=s.find('<article'); a=s.find('>',a)+1
    z=s.find('</article>')
    out=s[:a]+body+s[z:]
    selfurl=re.search(r'<link data-seo="1" rel="canonical" href="([^"]+)"',s)
    selfurl=selfurl.group(1) if selfurl else None
    out=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),out,count=1,flags=re.S)
    out=re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    out=re.sub(r'(<meta data-seo="1" property="og:title" content=")[^"]*',lambda m:m.group(1)+E(title),out,count=1)
    out=re.sub(r'(<meta name="twitter:title" content=")[^"]*',lambda m:m.group(1)+E(title),out,count=1)
    out=re.sub(r'(<meta name="twitter:description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    out=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    if selfurl: out=out.replace(selfurl,canon)
    out=re.sub(r'(<link data-seo="1" rel="canonical" href=")[^"]*',lambda m:m.group(1)+canon,out,count=1)
    # drop any hreflang inherited from the template page so the pair always matches this page
    out=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"\s*/?>','',out)
    alt='<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/><link rel="alternate" hreflang="x-default" href="%s"/>'%(ar_href,en_href,ar_href)
    out=out.replace('</head>',alt+ld+'</head>',1)
    open(dst,'w',encoding='utf-8').write(out)
    return len(out)
import json as _json
_clubs_ar = sorted(teams, key=lambda x: (x['letter'], x['ar']))
_event_ar = {"@context":"https://schema.org","@type":"SportsEvent",
  "name":"بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)",
  "alternateName":"FIBA Women's Basketball League Africa 2026",
  "startDate":"2026-12-11","endDate":"2026-12-20","sport":"Basketball",
  "eventStatus":"https://schema.org/EventScheduled",
  "eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",
  "location":{"@type":"Place","name":"القاهرة، مصر","address":{"@type":"PostalAddress","addressLocality":"القاهرة","addressCountry":"EG"}},
  "organizer":{"@type":"Organization","name":"FIBA Africa"},
  "url":"https://egybasketball.com/p/wbla-2026.html"}
_list_ar = {"@context":"https://schema.org","@type":"ItemList","name":"الأندية المشاركة في WBLA 2026",
  "numberOfItems":len(_clubs_ar),
  "itemListElement":[{"@type":"ListItem","position":i,"name":c['ar'],
     "url":"https://egybasketball.com/p/wbla-team-%d.html"%c['id']} for i,c in enumerate(_clubs_ar,1)]}
_event_en = dict(_event_ar); _event_en["name"]="FIBA Women's Basketball League Africa 2026 (WBLA)"
_event_en["location"]={"@type":"Place","name":"Cairo, Egypt","address":{"@type":"PostalAddress","addressLocality":"Cairo","addressCountry":"EG"}}
_event_en["url"]="https://egybasketball.com/en/p/wbla-2026.html"
_list_en = {"@context":"https://schema.org","@type":"ItemList","name":"Clubs at WBLA 2026","numberOfItems":len(_clubs_ar),
  "itemListElement":[{"@type":"ListItem","position":i,"name":EN_NAME.get(c['ar'],c['ar']),
     "url":"https://egybasketball.com/en/p/wbla-team-%d.html"%c['id']} for i,c in enumerate(_clubs_ar,1)]}
def _ld(*objs):
    return ''.join('<script type="application/ld+json">%s</script>'%_json.dumps(o,ensure_ascii=False) for o in objs)
LD_AR=_ld(_event_ar,_list_ar); LD_EN=_ld(_event_en,_list_en)
DESC_AR='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بالقاهرة ١١-٢٠ ديسمبر: الأهلي حامل اللقب والمستضيف مع فيروفياريو مابوتو وبريميرو دي أجوستو و١١ نادياً آخر.'
DESC_EN="WBLA 2026 in Cairo, 11-20 December: Al Ahly defend the title at home against Ferroviario Maputo, 1º de Agosto and 10 more clubs."
print('ar',shell(R+'p/z-dk-u20-girls.html',R+'p/wbla-2026.html',BODY_AR,'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) | Egy Basketball',DESC_AR,'https://egybasketball.com/p/wbla-2026.html','https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/p/wbla-2026.html',LD_AR))
print('en',shell(R+'en/p/en-c-u20-girls.html',R+'en/p/wbla-2026.html',BODY_EN,"FIBA Women's Basketball League Africa 2026 (WBLA) | Egy Basketball",DESC_EN,'https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/p/wbla-2026.html',LD_EN))
# ---- history page (moved out of the tournament page) ----
_wp_ar={"@context":"https://schema.org","@type":"WebPage","name":"تاريخ بطولة إفريقيا للأندية لكرة السلة سيدات",
        "inLanguage":"ar","url":"https://egybasketball.com/p/wbla-history.html",
        "about":{"@type":"SportsOrganization","name":"FIBA Africa"}}
_wp_en=dict(_wp_ar); _wp_en["name"]="FIBA Women's Basketball League Africa history"; _wp_en["inLanguage"]="en"
_wp_en["url"]="https://egybasketball.com/en/p/wbla-history.html"
HIST_AR='<div dir="rtl" style="text-align:right;max-width:1000px;margin:0 auto">'+CSS+'<div class="wb-h"><h1>تاريخ WBLA</h1><div class="sub2">بطولة إفريقيا للأندية لكرة السلة سيدات</div><div class="sub">كل النسخ من 2005 لحد 2026 · المستضيف والبطل والوصيف · وأكثر الأندية تتويجًا</div></div>'+''.join(hb)+'<p><a class="wb-a" href="wbla-2026.html">بطولة 2026: الفرق الاثنا عشر والمجموعات وجدول المباريات</a></p></div>'
HIST_EN='<div dir="ltr" style="text-align:left;max-width:1000px;margin:0 auto">'+CSS_EN+'<div class="wb-h"><h1>WBLA history</h1><div class="sub2">FIBA Women\'s Basketball League Africa</div><div class="sub">Every edition from 2005 to 2026 · host, winner and runner-up · most decorated clubs</div></div>'+''.join(he)+'<p><a class="wb-a" href="wbla-2026.html">WBLA 2026: the twelve clubs, the groups and the schedule</a></p></div>'
_T_AR='تاريخ بطولة إفريقيا للأندية لكرة السلة سيدات: كل الأبطال من 2005 | Egy Basketball'
_D_AR='سجل نسخ بطولة إفريقيا للأندية لكرة السلة سيدات من 2005 لحد 2026: المستضيف والبطل والوصيف كل موسم، وأكثر الأندية تتويجًا حسب فيبا.'
_T_EN="FIBA Women's Basketball League Africa history: every champion since 2005 | Egy Basketball"
_D_EN="Every WBLA edition since 2005: the host, the winner and the runner-up season by season, plus the most decorated clubs according to FIBA."
print('hist-ar',shell(R+'p/z-dk-u20-girls.html',R+'p/wbla-history.html',HIST_AR,_T_AR,_D_AR,'https://egybasketball.com/p/wbla-history.html','https://egybasketball.com/en/p/wbla-history.html','https://egybasketball.com/p/wbla-history.html',_ld(_wp_ar)))
print('hist-en',shell(R+'en/p/en-c-u20-girls.html',R+'en/p/wbla-history.html',HIST_EN,_T_EN,_D_EN,'https://egybasketball.com/en/p/wbla-history.html','https://egybasketball.com/en/p/wbla-history.html','https://egybasketball.com/p/wbla-history.html',_ld(_wp_en)))
from wbla_team_data import DATA
def facts_ar(tm,d,x=None):
    rows=[('الاسم الرسمي',d['en']),('الاسم العربي',tm['ar']),('المدينة',d['city_ar']),('البلد',d['country_ar'])]
    if d['founded']: rows.append(('سنة التأسيس',d['founded']))
    if d['owner_ar']: rows.append(('الجهة المالكة / التابعة',d['owner_ar']))
    if d['arena']: rows.append(('الملعب',d['arena']))
    if d['coach_ar']: rows.append(('المدير الفني',d['coach_ar']))
    if d['history_ar']: rows.append(('المشاركة في البطولة',d['history_ar']))
    if x:
        if x['local'].split(' (')[0] not in d['en']: rows.insert(0,('الاسم المحلي',x['local']))
        rows.append(('الدوري المحلي',x['league_ar']))
    rows.append(('المجموعة','المجموعة %s'%tm['letter']))
    return '<div class="tw"><table class="wb-t"><tbody>'+''.join('<tr><th style="text-align:right;width:34%%">%s</th><td>%s</td></tr>'%(E(k),E(v)) for k,v in rows)+'</tbody></table></div>'
def facts_en(tm,d,x=None):
    rows=[('Official name',d['en']),('Arabic name',tm['ar']),('City',d['city_en']),('Country',d['country_en'])]
    if d['founded']: rows.append(('Founded',d['founded']))
    if d['owner_en']: rows.append(('Owner / parent body',d['owner_en']))
    if d['arena']: rows.append(('Arena',d['arena']))
    if d['coach_en']: rows.append(('Head coach',d['coach_en']))
    if d['history_en']: rows.append(('WBLA record',d['history_en']))
    if x:
        if x['local'].split(' (')[0] not in d['en']: rows.insert(0,('Local name',x['local']))
        rows.append(('Domestic league',x['league_en']))
    rows.append(('Group','Group %s'%tm['letter']))
    return '<div class="tw"><table class="wb-t"><tbody>'+''.join('<tr><th style="text-align:left;width:34%%">%s</th><td>%s</td></tr>'%(E(k),E(v)) for k,v in rows)+'</tbody></table></div>'
from wbla_team_extra import EXTRA
CLUB_OF={r[0]:r[1] for r in db.execute('select id,club_id from teams where id between 600 and 700')}
def _cut(t,n=155):
    return t if len(t)<=n else t[:t.rfind(' ',0,n)].rstrip('،,.;')+'.'
_ORDER=[t['id'] for t in sorted(teams,key=lambda x:(x['letter'],x['ar']))]
def others_ar(tid):
    return '<ul>'+''.join('<li><a class="wb-a" href="%s">%s</a></li>'%(team_slug(o),E(SHORT_AR.get(NAME_OF[o],NAME_OF[o]))) for o in _ORDER if o!=tid)+'</ul>'
def others_en(tid):
    return '<ul>'+''.join('<li><a class="wb-a" href="%s">%s</a></li>'%(team_slug(o),E(EN_NAME.get(NAME_OF[o],NAME_OF[o]))) for o in _ORDER if o!=tid)+'</ul>'
NAME_OF={t['id']:t['ar'] for t in teams}
def team_ld(tid,d,x,lang):
    o={"@context":"https://schema.org","@type":"SportsTeam","name":x['local'],"alternateName":d['ar'],
       "sport":"Basketball","url":"https://egybasketball.com/%sp/wbla-team-%d.html"%('en/' if lang=='en' else '',tid),
       "homeLocation":{"@type":"Place","name":x['local'] and ("%s, %s"%(d['city_en'],d['country_en']))}}
    if d['founded']: o["foundingDate"]=d['founded']
    o["memberOf"]={"@type":"SportsOrganization","name":x['league_en']}
    o["address"]={"@type":"PostalAddress","addressLocality":d['city_en'],"addressCountry":d['country_en']}
    return _ld(o)


_MON = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def _fmt_date_en(d):
    try:
        y, m, day = [int(x) for x in d.split('-')]
        return '%d %s %d' % (day, _MON[m - 1], y)
    except Exception:
        return d


_AR_MON = ('يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر',
           'أكتوبر', 'نوفمبر', 'ديسمبر')


def _fmt_date_ar(d):
    try:
        y, m, day = [int(x) for x in d.split('-')]
        return '%d %s %d' % (day, _AR_MON[m - 1], y)
    except Exception:
        return d


def team_games_ar(tid, letter):
    """This team's tournament games in Arabic: date, opponent, group, score or tip-off time."""
    rows = db.execute("select id, match_date, match_time, team_a_id, team_b_id, score_a, score_b,"
                      " status from matches where tournament_id = 115 and status in ('scheduled','finished') and (team_a_id = ? or"
                      " team_b_id = ?) order by match_date, match_time", (tid, tid)).fetchall()
    if not rows:
        return '<div class="wb-note">مفيش مباريات متسجلة للفريق ده لحد دلوقتي.</div>'
    out = ['<div class="tw"><table class="wb-t"><thead><tr><th>التاريخ</th><th>الفريق المنافس</th>'
           '<th>المجموعة</th><th>النتيجة</th></tr></thead><tbody>']
    for r in rows:
        opp = r['team_b_id'] if r['team_a_id'] == tid else r['team_a_id']
        mine = r['score_a'] if r['team_a_id'] == tid else r['score_b']
        theirs = r['score_b'] if r['team_a_id'] == tid else r['score_a']
        if r['status'] == 'finished' and mine is not None:
            res = '<b>%d-%d</b>' % (mine, theirs)
        else:
            res = (r['match_time'] or '-')
        out.append('<tr><td>%s</td><td class="l"><a class="wb-a" href="wbla-match-%d.html">%s</a></td>'
                   '<td>%s</td><td dir="ltr">%s</td></tr>'
                   % (E(_fmt_date_ar(r['match_date'])), r['id'],
                      E(SHORT_AR.get(NAME_OF[opp], NAME_OF[opp])), letter, res))
    out.append('</tbody></table></div>')
    out.append('<p style="font-size:13px;color:#555">المواعيد بتوقيت القاهرة، وكل مباراة ليها صفحة '
               'فيها التشكيل والشيت الرسمي وترتيب المجموعة.</p>')
    return ''.join(out)

def team_games_en(tid, letter):
    """This team's tournament games in English: date, opponent, group, score or tip-off time."""
    rows = db.execute("select id, match_date, match_time, team_a_id, team_b_id, score_a, score_b,"
                      " status from matches where tournament_id = 115 and status in ('scheduled','finished') and (team_a_id = ? or"
                      " team_b_id = ?) order by match_date, match_time", (tid, tid)).fetchall()
    if not rows:
        return '<div class="wb-note">No fixtures have been listed for this club yet.</div>'
    out = ['<div class="tw"><table class="wb-t"><thead><tr><th>Date</th><th>Opponent</th>'
           '<th>Group</th><th>Result</th></tr></thead><tbody>']
    for r in rows:
        opp = r['team_b_id'] if r['team_a_id'] == tid else r['team_a_id']
        mine = r['score_a'] if r['team_a_id'] == tid else r['score_b']
        theirs = r['score_b'] if r['team_a_id'] == tid else r['score_a']
        if r['status'] == 'finished' and mine is not None:
            res = '<b>%d-%d</b>' % (mine, theirs)
        else:
            res = (r['match_time'] or '-')
        out.append('<tr><td>%s</td><td class="l"><a class="wb-a" href="wbla-match-%d.html">%s</a></td>'
                   '<td>%s</td><td dir="ltr">%s</td></tr>'
                   % (_fmt_date_en(r['match_date']), r['id'], E(EN_NAME.get(NAME_OF[opp], NAME_OF[opp])),
                      letter, res))
    out.append('</tbody></table></div>')
    out.append('<p style="font-size:13px;color:#555">Cairo time. Every match links to its own page '
               'with the line-ups, the official box score and the group table.</p>')
    return ''.join(out)

for tm in teams:
    sl=team_slug(tm['id']); d=DATA[tm['id']]; x=EXTRA[tm['id']]
    ar=['<div dir="rtl" style="text-align:right">',CSS,
        '<div class="wb-h"><h1>%s</h1><div class="sub">%s · المجموعة %s · بطولة إفريقيا للأندية لكرة السلة سيدات 2026</div></div>'%(E(d['ar']),E(d['country_ar']),tm['letter']),
        '<p>%s</p>'%E(x['desc_ar']),
        '<h2>بيانات النادي</h2>']
    ar.append(facts_ar(tm,d,x))
    if d['players_ar']:
        ar.append('<h2>لاعبات بارزات حسب فيبا</h2><ul>'+''.join('<li>%s%s</li>'%(E(n),(' — '+E(r)) if r else '') for n,r in d['players_ar'])+'</ul>')
        ar.append('<p style="font-size:13px;color:#555">الأسماء والمراكز زي ما ذكرتها فيبا في مقال Meet the Team. من غير أرقام قمصان.</p>')
    if d['note_ar']: ar.append('<div class="wb-note">%s</div>'%E(d['note_ar']))
    ar.append('<h2>النتايج والمواعيد</h2>'+team_games_ar(tm['id'], tm['letter']))
    ar.append('<h2>أندية أخرى في البطولة</h2>'+others_ar(tm['id']))
    ar.append('<p><a class="wb-a" href="wbla-2026.html">كل البطولة: الفرق والمجموعات وجدول المباريات</a> · <a class="wb-a" href="club-c%d.html">صفحة النادي على الموقع</a></p>'%CLUB_OF.get(tm['id'],0))
    ar.append('<p style="font-size:12px;color:#777">المصادر: %s</p></div>'%E(' · '.join(x['src'])))
    _short=re.sub(r'\s*\(.*?\)\s*','',d['ar']).strip()
    _loc_short=x['local'].split(' (')[0]
    _ta='%s (%s) — كرة السلة في %s، %s | WBLA 2026'%(_short,_loc_short,d['city_ar'],d['country_ar'])
    _loc_short=x['local'].split(' (')[0]
    _nm=_short if _loc_short in _short else '%s (%s)'%(_short,_loc_short)
    _td=_cut('%s — كرة السلة في %s، %s. %s. %s.'%(_nm,d['city_ar'],d['country_ar'],x['league_ar'],d['history_ar']))
    shell(R+'p/z-dk-u20-girls.html',R+'p/'+sl,''.join(ar),_ta,_td,'https://egybasketball.com/p/'+sl,'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/p/'+sl,team_ld(tm['id'],d,x,'ar'))
    en2=['<div dir="ltr" style="text-align:left">',CSS,
        '<div class="wb-h"><h1>%s</h1><div class="sub">%s · Group %s · FIBA Women\'s Basketball League Africa 2026</div></div>'%(E(d['en']),E(d['country_en']),tm['letter']),
        '<p>%s</p>'%E(x['desc_en']),
        '<h2>Club facts</h2>']
    en2.append(facts_en(tm,d,x))
    if d['players_en']:
        en2.append('<h2>Notable players named by FIBA</h2><ul>'+''.join('<li>%s%s</li>'%(E(n),(' - '+E(r)) if r else '') for n,r in d['players_en'])+'</ul>')
        en2.append('<p style="font-size:13px;color:#555">Names and positions as listed in FIBA\'s Meet the Team article. No shirt numbers.</p>')
    if d['note_en']: en2.append('<div class="wb-note">%s</div>'%E(d['note_en']))
    en2.append('<h2>Results and fixtures</h2>'+team_games_en(tm['id'], tm['letter']))
    en2.append('<h2>Other clubs in the tournament</h2>'+others_en(tm['id']))
    en2.append('<p><a class="wb-a" href="wbla-2026.html">Full tournament: teams, groups and schedule</a> · <a class="wb-a" href="club-c%d.html">Club page on the site</a></p>'%CLUB_OF.get(tm['id'],0))
    en2.append('<p style="font-size:12px;color:#777">Sources: %s</p></div>'%E(' · '.join(x['src'])))
    _te='%s — basketball in %s, %s | WBLA 2026'%(x['local'],d['city_en'],d['country_en'])
    _tde=_cut('%s — %s club in %s, %s. %s. %s.'%(x['local'],x['basket_local'],d['city_en'],d['country_en'],x['league_en'],d['history_en']))
    shell(R+'en/p/en-c-u20-girls.html',R+'en/p/'+sl,''.join(en2),_te,_tde,'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/p/'+sl,team_ld(tm['id'],d,x,'en'))
print('team pages',len(teams)*2)
