import re, io, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
P = os.path.join(ROOT, 'p/ittihad-alexandria-basketball-history.html')
t = open(P, encoding='utf-8').read()
if 'data-ithl="1"' in t:
    print('already done'); raise SystemExit
old_lead_re = re.compile(r'<p class="lead">.*?</p>', re.S)
new_lead = ('<p class="lead">الاتحاد السكندري من أكثر أندية مصر تتويجاً في كرة السلة، واسم ثابت على منصات التتويج منذ السبعينيات. '
            'تجمع هذه الصفحة ألقاب فريق الرجال في مكان واحد: كل لقب بسنة تتويجه، مفصولاً بين ما توثقه السجلات الرسمية والتغطية الصحفية المستقلة، '
            'وما ينشره النادي عن سجلاته الخاصة. (آخر تحديث: ديسمبر 2026)</p>')
chips = ['14 لقب دوري', '13 كأس مصر', '4 كأس سوبر', '7 ألقاب عربية', 'لقب أفريقي 1987', '9 دوري مرتبط']
span = '<span style="background:#FFF4E8;border:1px solid #E8590C;border-radius:16px;padding:4px 12px;font-weight:700;color:#1B2A41;font-size:14px;white-space:nowrap">%s</span>'
block = ('<div data-ithl="1" style="display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 18px">' + ''.join(span % c for c in chips) + '</div>')
m = old_lead_re.search(t)
if not m:
    print('LEAD NOT FOUND'); raise SystemExit(1)
t = t[:m.start()] + new_lead + block + t[m.end():]
open(P, 'w', encoding='utf-8').write(t)
print('done')
