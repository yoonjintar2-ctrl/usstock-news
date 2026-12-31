#!/bin/bash
# 맥 없이 유튜브 업로드 맡기기: 완성 영상을 yt-queue 브랜치에 올리면 Actions(yt-upload)가 API로 올리고 video/uploaded.json 에 기록한다.
# bash scripts/video/yt_queue.sh <key 예: 2026-11-28:top2> <mp4> <thumb.jpg> <대본 json(title/description/tags)> [publish_at ISO]
set -e
KEY=$1; MP4=$2; TH=$3; SPEC=$4; PA=$5
case "$KEY" in *:top|*:top2) [ -f "$(dirname "$0")/../../video/LUNCH_OFF" ] && { echo '점심 영상은 중단됨(video/LUNCH_OFF) — 올리지 않는다'; exit 0; };; esac
python3 $(dirname "$0")/phone_check.py gate "$MP4" || exit 7   # 12/31: 검수 안 한 영상·옛 그림으로 만든 영상은 못 올린다
# 12/4: 8비트(top)는 기본 12:10 KST 예약 공개(점심 노출). 이미 11:55 가 지났거나 예약 시각이 10분 안이면 바로 공개.
if [ -z "$PA" ] && [ "${KEY##*:}" = "top" ]; then PA="${KEY%%:*}T12:10:00+09:00"; fi
if [ -n "$PA" ]; then
  PA=$(python3 -c "import datetime as d,sys;t=d.datetime.fromisoformat(sys.argv[1]);print('' if t-d.datetime.now(d.timezone.utc)<d.timedelta(minutes=10) else sys.argv[1])" "$PA")
  echo "공개: ${PA:-지금 바로}"
fi
R=$(cd "$(dirname "$0")/../.." && pwd); W=/tmp/ytq_$$; rm -rf $W
git -C $R fetch -q origin yt-queue 2>/dev/null && git -C $R worktree add -q $W origin/yt-queue 2>/dev/null || { git -C $R worktree add -q --detach $W && (cd $W && git checkout -q --orphan yt-queue && git rm -rqf . 2>/dev/null || true); }
D=$W/q/${KEY//:/_}; mkdir -p $D
cp "$MP4" $D/video.mp4; cp "$TH" $D/thumb.jpg 2>/dev/null || true; cp "$SPEC" $D/spec.json
python3 -c "import json,sys;json.dump({'key':sys.argv[1],'publish_at':sys.argv[2]},open(sys.argv[3],'w'))" "$KEY" "$PA" $D/job.json
cd $W && git add -A q && git commit -qm "업로드 대기 $KEY" && for i in 1 2 3; do git push -q origin HEAD:yt-queue && break; git pull -q --rebase origin yt-queue; done
cd $R && git worktree remove --force $W
# push 트리거는 yt-queue 브랜치에 워크플로 파일이 없어 안 돈다 → main 의 yt-upload 를 직접 실행
gh api -X POST repos/yoonjintar2-ctrl/usstock-news/actions/workflows/yt-upload.yml/dispatches -f ref=main >/dev/null && echo "yt-upload 실행 요청함"
echo "yt-queue 에 올림: $KEY (몇 분 뒤 video/uploaded.json 확인)"
