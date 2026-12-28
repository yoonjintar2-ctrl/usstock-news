#!/bin/bash
# AI 투자기록 채널(옛 SOXL 올인) 영상 실행기 — docs/RUNBOOK_SOXL.md 순서대로 부른다. KEY 예: 2026-12-24-a (하루 1편, 끝은 항상 a), 대본 = video/soxl/KEY.json
#   setup | job KEY | fetch KEY | make KEY | queue KEY [공개시각 ISO] | check
set -e
R=$(cd "$(dirname "$0")/../../.." && pwd); X=$R/scripts/video/soxl; K=/home/claude/pixel_kit; OUTV=/home/claude/vid; REPO=yoonjintar2-ctrl/usstock-news; mkdir -p $OUTV
cmd=$1; KEY=$2; S=$R/video/soxl/$KEY.json; J=soxl_${KEY//-/}
case $cmd in
setup)
  bash $R/scripts/video/daily.sh setup $R/kit/daily_kit.tgz
  M=/home/claude/mascot3d_cute; rm -rf $M; cp -r /home/claude/mascot3d $M; mv $M/usb_mascot.py $M/usb_base.py; cp $X/cute_mascot.py $M/usb_mascot.py
  A=/home/claude/pig_actions; if git -C $R fetch -q --depth 1 origin soxl-actions2 2>/dev/null; then N=$(git -C $R rev-parse FETCH_HEAD); [ "$(cat $A/.sha 2>/dev/null)" = "$N" ] || { rm -rf $A; mkdir -p $A; git -C $R archive FETCH_HEAD | tar x -C $A && echo $N > $A/.sha; }; else echo '동작 모음 없음(그냥 진행)'; fi
  (cd $X/w3d && npm i --silent --no-save three@0.160.0 >/dev/null 2>&1); ls $X/w3d/node_modules/three/build/three.min.js ;;
job)
  python3 $R/scripts/video/top_job.py $S $J $R/tts/typecast/$J.json
  cd $R && find tts/typecast -name 'soxl_*.json' -mtime +4 -delete; git add tts/typecast video/soxl && git commit -qm "SOXL 목소리 작업 $KEY" && git pull -q --rebase --autostash && git push -q && echo "$J" ;;
fetch) bash $R/scripts/video/daily.sh fetch $J /tmp/c_$J ;;
make)
  cp $R/scripts/video/shorts/top8.py $R/scripts/video/narr_prep.py $K/; cd $K; C=/tmp/c_$J; export PIXEL_KIT=$K MASCOT3D=/home/claude/mascot3d_cute
  O=$K/top_$(python3 -c "import json;print(json.load(open('$S'))['vid'])")/out
  python3 $R/scripts/video/pitch_check.py $C | tail -5 || true
  TOP8_SPEC=$S python3 narr_prep.py $C - top8 | tail -2; python3 top8.py $S times
  python3 -c "import json,sys;t=json.load(open('$O/spec.json'))['total'];print('길이',t);sys.exit(t>45)" || { echo '!! 45초 넘음 — 줄을 줄이고 다시'; exit 3; }
  python3 top8.py $S audio; python3 $X/soxl3d.py $S qa || exit 5
  python3 $X/soxl3d.py $S mascot; rm -rf $O/px3; python3 $X/soxl3d.py $S frames
  python3 $X/soxl3d.py $S encode $OUTV/soxl-$KEY.mp4 || exit 6
  python3 $X/thumb.py $S $O $OUTV/soxl-$KEY-thumb.jpg; echo "완성 $OUTV/soxl-$KEY.mp4" ;;
queue)
  PA=$3; W=/tmp/sq_$$; cd $R; git fetch -q origin soxl-queue 2>/dev/null && git worktree add -q --detach $W origin/soxl-queue || { git worktree add -q --detach $W; (cd $W && git checkout -q --orphan soxl-queue && git rm -rqf . ); }
  D=$W/q/$KEY; mkdir -p $D; cp $OUTV/soxl-$KEY.mp4 $D/video.mp4; cp $OUTV/soxl-$KEY-thumb.jpg $D/thumb.jpg; cp $S $D/spec.json
  python3 -c "import json;json.dump({'key':'$KEY','publish_at':'$PA'},open('$D/job.json','w'))"
  (cd $W && git add -A q && git commit -qm "대기 $KEY" && git push -q origin HEAD:soxl-queue); git worktree remove --force $W
  gh api -X POST repos/$REPO/actions/workflows/soxl-upload.yml/dispatches -f ref=main -f 'inputs[mode]=upload' && echo "업로드 요청 $KEY ${PA:-바로 공개}" ;;
check) gh api -X POST repos/$REPO/actions/workflows/soxl-upload.yml/dispatches -f ref=main -f 'inputs[mode]=check' && echo '연결 확인 요청' ;;
*) echo "모르는 명령"; exit 1 ;;
esac
