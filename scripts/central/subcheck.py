# -*- coding: utf-8 -*-
"""Submission watcher: reads the basket-directory KV directly (Cloudflare API, no admin key),
compares with the seen-state files in /tmp and prints NEW lines for new submissions,
club opportunity ads (NEW-AD) and new reports on an ad (NEW-REPORT)."""
import json, os, urllib.parse, urllib.request

TOK = open(os.environ.get('VAULT', '/home/sandbox/.vault') + '/cloudflare-api-token-basket-egypt-directory-ac90cc/password').read().strip()
ACC = 'abbaf8b8a64822be51b9d7f961efe48a'
NS = 'c48218ad045b4b6ead01cfdfd3e167af'
BASE = 'https://api.cloudflare.com/client/v4/accounts/%s/storage/kv/namespaces/%s/' % (ACC, NS)
H = {'Authorization': 'Bearer ' + TOK}

def keys(prefix):
    out, cur = [], ''
    while True:
        u = BASE + 'keys?limit=1000&prefix=' + urllib.parse.quote(prefix) + ('&cursor=' + urllib.parse.quote(cur) if cur else '')
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        out += [k['name'] for k in d.get('result', [])]
        cur = (d.get('result_info') or {}).get('cursor') or ''
        if not cur: break
    return out

def value(name):
    return json.load(urllib.request.urlopen(urllib.request.Request(BASE + 'values/' + urllib.parse.quote(name, safe=''), headers=H), timeout=30))

def items(prefix):
    out = []
    for k in keys(prefix):
        try: out.append(value(k))
        except Exception: pass
    return out

new = 0
seen_f = '/tmp/sub_seen.txt'
seen = set(open(seen_f).read().split()) if os.path.exists(seen_f) else {'189c7a71-3753-4377-b23a-aa629a410f3d'}
for it in items('e:'):
    if it.get('id') in seen: continue
    print('NEW', it.get('id'), it.get('type'), it.get('governorate') or it.get('gov') or it.get('city'), it.get('status'))
    seen.add(it.get('id')); new += 1
open(seen_f, 'w').write(' '.join(sorted(seen)))
print('new count', new)

# club opportunity ads + their reports
rep = {}
for k in keys('r:'):
    try: r = value(k)
    except Exception: continue
    e = rep.setdefault(r.get('id'), {'count': 0, 'reasons': {}})
    e['count'] += 1
    e['reasons'][r.get('reason', '?')] = e['reasons'].get(r.get('reason', '?'), 0) + 1
f = '/tmp/opp_seen.json'
old = json.load(open(f)) if os.path.exists(f) else {}
for it in items('o:'):
    n = rep.get(it.get('id'), {}).get('count', 0)
    if it.get('id') not in old: print('NEW-AD', it.get('id'), it.get('kind'), it.get('gov'), it.get('status'))
    elif n > old[it.get('id')]: print('NEW-REPORT', it.get('id'), 'reports', n, 'reasons', rep[it.get('id')]['reasons'])
    old[it.get('id')] = n
json.dump(old, open(f, 'w'))

f = '/tmp/acad_seen.json'
old = set(json.load(open(f))) if os.path.exists(f) else set()
for it in items('a:'):
    if it.get('id') not in old:
        print('NEW-ACADEMY', it.get('id'), it.get('request_type')); old.add(it.get('id'))
json.dump(sorted(old), open(f, 'w'))

f = '/tmp/story_seen.json'
old = set(json.load(open(f))) if os.path.exists(f) else set()
for it in items('s:'):
    if it.get('id') not in old:
        print('NEW-STORY', it.get('id'), it.get('role')); old.add(it.get('id'))
json.dump(sorted(old), open(f, 'w'))
