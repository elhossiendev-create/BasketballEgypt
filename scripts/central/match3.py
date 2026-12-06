import sqlite3, json, re
from collections import defaultdict, Counter

def norm(s):
    if s is None: return ''
    s = str(s).strip()
    s = s.replace('ى','ي').replace('ئ','ي')
    s = re.sub('[أإآ]','ا',s).replace('ة','ه')
    s = s.replace('ؤ','و')
    s = re.sub(r'[.\s]+','',s)
    s = s.replace('الاتحادالسكندري','الاتحاد')
    s = s.replace('الجهادالرياضي','الجهاد').replace('رايهالاسكندريه','رايه').replace('سبووتنج','سبورتنج')
    return s

con = sqlite3.connect('/tmp/central/multi_v3.db')
con.row_factory = sqlite3.Row
rows = con.execute("""
SELECT m.id, m.tournament_id, m.match_date, m.status, m.score_a, m.score_b, m.stage_id,
       ta.name_ar an, tb.name_ar bn, s.name_ar stage
FROM matches m LEFT JOIN teams ta ON ta.id=m.team_a_id LEFT JOIN teams tb ON tb.id=m.team_b_id
LEFT JOIN stages s ON s.id=m.stage_id
WHERE m.tournament_id IN (2,4,6,8,10,12,14,16)""").fetchall()

by_pairdate = defaultdict(list)
sched_nodate = defaultdict(list)
for r in rows:
    d = dict(r)
    key = (d['tournament_id'], frozenset([norm(d['an']), norm(d['bn'])]), d['match_date'])
    by_pairdate[key].append(d)
    if d['status']=='scheduled' and not d['match_date']:
        sched_nodate[(d['tournament_id'], frozenset([norm(d['an']), norm(d['bn'])]))].append(d)

xlsx = json.load(open('/tmp/alex/matches.json'))
updates, missing, already, conflicts = [], [], 0, []
used = set()
for x in xlsx:
    pa, pb = norm(x['team_a']), norm(x['team_b'])
    key = (x['tournament_id'], frozenset([pa, pb]), x['date'])
    cands = by_pairdate.get(key, [])
    sched_c = [c for c in cands if c['status']=='scheduled' and c['id'] not in used]
    fin_c = [c for c in cands if c['status']=='finished']
    if sched_c:
        pick = sched_c[0]; used.add(pick['id'])
        sa, sb = (x['score_a'], x['score_b']) if norm(pick['an'])==pa else (x['score_b'], x['score_a'])
        wo = 1 if 'انسحاب' in (x['note'] or '') else 0
        updates.append(dict(id=pick['id'], tid=x['tournament_id'], date=x['date'], an=pick['an'], bn=pick['bn'],
                            sa=sa, sb=sb, wo=wo, stage=pick['stage'], sheet=x['sheet']))
    elif fin_c:
        c = fin_c[0]
        sa, sb = (x['score_a'], x['score_b']) if norm(c['an'])==pa else (x['score_b'], x['score_a'])
        if c['score_a']!=sa or c['score_b']!=sb:
            conflicts.append(dict(id=c['id'], tid=x['tournament_id'], date=x['date'], an=c['an'], bn=c['bn'],
                                  db=(c['score_a'],c['score_b']), xlsx=(sa,sb), stage=c['stage'], sheet=x['sheet']))
        already += 1
    else:
        # try scheduled with no date
        nk = (x['tournament_id'], frozenset([pa, pb]))
        ndc = [c for c in sched_nodate.get(nk, []) if c['id'] not in used]
        if ndc:
            pick = ndc[0]; used.add(pick['id'])
            sa, sb = (x['score_a'], x['score_b']) if norm(pick['an'])==pa else (x['score_b'], x['score_a'])
            wo = 1 if 'انسحاب' in (x['note'] or '') else 0
            updates.append(dict(id=pick['id'], tid=x['tournament_id'], date=x['date'], an=pick['an'], bn=pick['bn'],
                                sa=sa, sb=sb, wo=wo, stage=pick['stage'], sheet=x['sheet'], set_date=1))
        else:
            # retry with club alias and day/month swap
            alt_keys = []
            for a2, b2 in [(pa, pb)]:
                variants = [(a2, b2)]
                if a2 == 'المسلمين' or b2 == 'المسلمين':
                    variants.append((a2.replace('المسلمين','الشبانالمسلمين'), b2.replace('المسلمين','الشبانالمسلمين')))
                for va, vb in variants:
                    alt_keys.append((x['tournament_id'], frozenset([va, vb]), x['date']))
                    if x['date']:
                        y, mo, d = x['date'].split('-')
                        if int(d) <= 12 and int(mo) <= 12 and d != mo:
                            alt_keys.append((x['tournament_id'], frozenset([va, vb]), f'{y}-{d}-{mo}'))
            found = None
            for k in alt_keys:
                for c in by_pairdate.get(k, []):
                    if c['status'] == 'scheduled' and c['id'] not in used:
                        found = ('sched', c); break
                    if c['status'] == 'finished':
                        found = ('fin', c); break
                if found: break
            if found and found[0] == 'sched':
                pick = found[1]; used.add(pick['id'])
                sa, sb = (x['score_a'], x['score_b']) if norm(pick['an']) == norm(x['team_a']).replace('المسلمين','الشبانالمسلمين') or norm(pick['an']) == norm(x['team_a']) else (x['score_b'], x['score_a'])
                wo = 1 if 'انسحاب' in (x['note'] or '') else 0
                updates.append(dict(id=pick['id'], tid=x['tournament_id'], date=x['date'], an=pick['an'], bn=pick['bn'],
                                    sa=sa, sb=sb, wo=wo, stage=pick['stage'], sheet=x['sheet'], alias=1))
            elif found:
                already += 1
            else:
                missing.append(x)

json.dump(updates, open('/tmp/alex/updates.json','w'), ensure_ascii=False, indent=1)
json.dump(missing, open('/tmp/alex/missing.json','w'), ensure_ascii=False, indent=1)
json.dump(conflicts, open('/tmp/alex/conflicts.json','w'), ensure_ascii=False, indent=1)
print('updates:', len(updates), dict(Counter(u['tid'] for u in updates)))
print('already-finished OK:', already)
print('score conflicts:', len(conflicts))
for c in conflicts[:10]:
    print('  CONFLICT id%s t%s %s: %s v %s db=%s xlsx=%s (%s|%s)' % (c['id'], c['tid'], c['date'], c['an'], c['bn'], c['db'], c['xlsx'], c['stage'], c['sheet']))
print('missing fixtures:', len(missing), dict(Counter(x['tournament_id'] for x in missing)))
for x in missing[:12]:
    print('  MISS t%s %s %s %s-%s %s (%s)' % (x['tournament_id'], x['date'], x['team_a'], x['score_a'], x['score_b'], x['team_b'], x['sheet']))
