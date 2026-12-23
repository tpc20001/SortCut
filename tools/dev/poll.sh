#!/bin/bash
# 用法：poll.sh <commit>   等這個 commit 的 Build SortCut 跑完，印 BUILD success/failure <id>
SHA="$1"
for i in $(seq 1 110); do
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
