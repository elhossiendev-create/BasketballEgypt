#!/bin/bash
# Directory admin watch: new submissions, ads, academy requests and stories.
# Prints NEW-* lines and a "new count" summary, and remembers what it has already seen.
# If the admin API does not answer with {"items": [...]} (a rejected key, an expired
# token, a worker error) it says so in one line and exits 1 instead of dying in a
# traceback. Seen-files are left untouched on a bad answer, so nothing is skipped later.
A=$(cat "${VAULT:-$HOME/.vault}/egy-basketball-admin-api-egybasketball-com-e4a00f/password")
BASE=https://basket-dir.basket-egypt.workers.dev/api/admin
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

fetch() {  # fetch <endpoint> <file> : exit 1 with one clear line unless the answer carries items
  if ! curl -s -H "Authorization: Bearer $A" "$BASE/$1" -o "$2"; then
    echo "subcheck: could not reach $1"
    exit 1
  fi
  if ! python3 -c 'import json,sys
d=json.load(open(sys.argv[1]))
sys.exit(0 if isinstance(d,dict) and isinstance(d.get("items"),list) else 1)' "$2" 2>/dev/null; then
    echo "subcheck: $1 returned no items: $(head -c 200 "$2")"
    exit 1
  fi
}

fetch list "$TMP/list.json"
python3 - "$TMP/list.json" <<'PY'
import sys,json,os
seen=set(open("/tmp/sub_seen.txt").read().split()) if os.path.exists("/tmp/sub_seen.txt") else {"189c7a71-3753-4377-b23a-aa629a410f3d"}
new=[i for i in json.load(open(sys.argv[1]))["items"] if i["id"] not in seen]
for i in new: print("NEW",i["id"],i.get("type"),i.get("governorate") or i.get("gov") or i.get("city"),i.get("status"))
open("/tmp/sub_seen.txt","w").write(" ".join(list(seen)+[i["id"] for i in new]))
print("new count",len(new))
PY

fetch opps "$TMP/opps.json"
python3 - "$TMP/opps.json" <<'PY'
import sys,json,os
f="/tmp/opp_seen.json"
seen=json.load(open(f)) if os.path.exists(f) else {}
for i in json.load(open(sys.argv[1]))["items"]:
    n=i.get("reports",{}).get("count",0)
    if i["id"] not in seen: print("NEW-AD",i["id"],i.get("kind"),i.get("gov"),i.get("status"))
    elif n>seen[i["id"]]: print("NEW-REPORT",i["id"],"reports",n,"reasons",i["reports"]["reasons"])
    seen[i["id"]]=n
json.dump(seen,open(f,"w"))
PY

fetch academy-list "$TMP/acad.json"
python3 - "$TMP/acad.json" <<'PY'
import sys,json,os
f="/tmp/acad_seen.json"
seen=set(json.load(open(f))) if os.path.exists(f) else set()
for i in json.load(open(sys.argv[1]))["items"]:
    if i["id"] not in seen: print("NEW-ACADEMY",i["id"],i.get("request_type")); seen.add(i["id"])
json.dump(list(seen),open(f,"w"))
PY

fetch story-list "$TMP/story.json"
python3 - "$TMP/story.json" <<'PY'
import sys,json,os
f="/tmp/story_seen.json"
seen=set(json.load(open(f))) if os.path.exists(f) else set()
for i in json.load(open(sys.argv[1]))["items"]:
    if i["id"] not in seen: print("NEW-STORY",i["id"],i.get("role")); seen.add(i["id"])
json.dump(list(seen),open(f,"w"))
PY
