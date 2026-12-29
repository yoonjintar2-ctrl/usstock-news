#!/bin/bash
# 사용: lab.sh 가지이름 꼬리표 "일감 일감 …"  → Actions 에서 그려 /home/claude/labout/꼬리표/ 로 받는다(최대 9분 기다림, 덜 끝났으면 같은 명령에 일감 대신 wait)
R=repos/yoonjintar2-ctrl/usstock-news; B=$1; T=$2; O=/home/claude/labout/$T; mkdir -p $O
if [ "$3" != wait ]; then gh api -X POST $R/actions/workflows/zoo-lab.yml/dispatches -f ref=$B -f "inputs[tag]=$T" -f "inputs[jobs]=$3" || exit 1; sleep 12; fi
ID=$(gh api "$R/actions/workflows/zoo-lab.yml/runs?per_page=60" --jq "[.workflow_runs[]|select(.display_title==\"zoo-lab $T\")][0].id")
for i in $(seq 26); do S=$(gh api $R/actions/runs/$ID --jq '"\(.status) \(.conclusion)"'); [[ $S == completed* ]] && break; sleep 20; done; echo "실행 $ID: $S"
gh api "$R/actions/runs/$ID/jobs?per_page=100" --jq '.jobs[]|select(.name!="plan")|"\(.name) \(.status) \(.conclusion) \(.id)"'
for f in $(gh api "$R/releases/tags/zoo-film" --jq '.id' | xargs -I{} gh api --paginate "$R/releases/{}/assets?per_page=100" --jq '.[].name' | grep "^lab-${T}__"); do curl -sL -o $O/${f#lab-${T}__} https://github.com/yoonjintar2-ctrl/usstock-news/releases/download/zoo-film/$f; done; ls $O
