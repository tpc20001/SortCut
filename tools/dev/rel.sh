#!/bin/bash
# 用法：bash tools/dev/rel.sh <版本，不加 V> "<標題>" "$(cat 說明.json)"　（說明.json＝一個字串陣列；要有推送權限；約 12～20 分鐘，最後印 BUILD success 才算好）
set -e
VER="$1"; TITLE="$2"; ITEMS="$3"
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
python3 - "$VER" "$ITEMS" <<'P'
import sys,json,re,datetime
ver,items=sys.argv[1],json.loads(sys.argv[2])
p='app/app.py';s=open(p,encoding='utf-8').read()
s=re.sub(r"^APP_VERSION = '[^']*'",f"APP_VERSION = '{ver}'",s,count=1,flags=re.M);open(p,'w',encoding='utf-8').write(s)
p='app/CHANGELOG.json';L=json.load(open(p,encoding='utf-8'))
L=[x for x in L if x.get('version')!=ver]
L.insert(0,{'version':ver,'date':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d'),'items':items})
json.dump(L,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
P
for f in app/*.py; do python3.11 -m py_compile "$f"; done
python3 tools/check_imports.py | tail -1
git add -A app tools .github
git commit -q -m "V$VER：$TITLE" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
SHA=$(git rev-parse HEAD)
git push -q origin main
echo "pushed $SHA"
for i in $(seq 1 260); do
  sleep 5
  J=$(curl -s "https://api.github.com/repos/tpc20001/sortcut/actions/runs?head_sha=$SHA&per_page=5")
  ST=$(echo "$J" | python3 -c "import sys,json
try:
  r=[x for x in json.load(sys.stdin).get('workflow_runs',[]) if x['name']=='Build SortCut']
  print((r[0]['status']+' '+str(r[0]['conclusion'])+' '+str(r[0]['id'])) if r else 'none')
except Exception as e: print('err')")
  case "$ST" in completed*) echo "BUILD $(echo $ST | cut -d' ' -f2) $(echo $ST | cut -d' ' -f3)"; exit 0;; esac
done
echo "BUILD timeout"
