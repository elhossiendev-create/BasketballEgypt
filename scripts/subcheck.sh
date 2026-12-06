A=$(cat ${VAULT:-$HOME/.vault}/basket-directory-admin-workers-dev-59f982/password)
curl -s -H "Authorization: Bearer $A" https://basket-dir.basket-egypt.workers.dev/api/admin/list | python3 -c '
import sys,json
seen=set(open("/tmp/sub_seen.txt").read().split()) if __import__("os").path.exists("/tmp/sub_seen.txt") else {"189c7a71-3753-4377-b23a-aa629a410f3d"}
new=[i for i in json.load(sys.stdin)["items"] if i["id"] not in seen]
for i in new: print("NEW",i["id"],i.get("type"),i.get("governorate") or i.get("gov") or i.get("city"),i.get("status"))
open("/tmp/sub_seen.txt","w").write(" ".join(list(seen)+[i["id"] for i in new]))
print("new count",len(new))'
curl -s -H "Authorization: Bearer $A" https://basket-dir.basket-egypt.workers.dev/api/admin/opps | python3 -c '
import sys,json,os
f="/tmp/opp_seen.json"
seen=json.load(open(f)) if os.path.exists(f) else {}
for i in json.load(sys.stdin)["items"]:
    n=i.get("reports",{}).get("count",0)
    if i["id"] not in seen: print("NEW-AD",i["id"],i.get("kind"),i.get("gov"),i.get("status"))
    elif n>seen[i["id"]]: print("NEW-REPORT",i["id"],"reports",n,"reasons",i["reports"]["reasons"])
    seen[i["id"]]=n
json.dump(seen,open(f,"w"))'
curl -s -H "Authorization: Bearer $A" https://basket-dir.basket-egypt.workers.dev/api/admin/academy-list | python3 -c '
import sys,json,os
f="/tmp/acad_seen.json"
seen=set(json.load(open(f))) if os.path.exists(f) else set()
for i in json.load(sys.stdin)["items"]:
    if i["id"] not in seen: print("NEW-ACADEMY",i["id"],i.get("request_type")); seen.add(i["id"])
json.dump(list(seen),open(f,"w"))'
curl -s -H "Authorization: Bearer $A" https://basket-dir.basket-egypt.workers.dev/api/admin/story-list | python3 -c '
import sys,json,os
f="/tmp/story_seen.json"
seen=set(json.load(open(f))) if os.path.exists(f) else set()
for i in json.load(sys.stdin)["items"]:
    if i["id"] not in seen: print("NEW-STORY",i["id"],i.get("role")); seen.add(i["id"])
json.dump(list(seen),open(f,"w"))'
