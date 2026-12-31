#!/bin/bash
# 팔자수첩: job KEY(목소리 요청) → fetch KEY → make KEY → queue KEY [공개시각 ISO] · KEY = 2026-12-25-a
set -e; R=$(cd "$(dirname "$0")/../../.." && pwd); X=$R/scripts/video/palja; KEY=$2; S=$R/video/palja/$KEY.json; J=palja_${KEY//-/}; OUTV=/home/claude/vid; mkdir -p $OUTV; REPO=yoonjintar2-ctrl/usstock-news
case $1 in
setup) bash $R/scripts/video/daily.sh setup $R/kit/daily_kit.tgz
  [ -f $R/video/palja/props/1f9b5.webp ] || { T=$(mktemp -d); (cd $T && npm pack @lobehub/fluent-emoji-3d@1.1.0 -s && tar xzf *.tgz && mkdir -p $R/video/palja/props && cp package/assets/*.webp $R/video/palja/props/); }; C=$R/video/palja/clips; mkdir -p $C; gh api --paginate "repos/$REPO/releases/$(gh api repos/$REPO/releases/tags/zoo-clips -q .id)/assets?per_page=100" -q '.[]|select(.name|endswith(".webm"))|.name+" "+.browser_download_url' 2>/dev/null | while read n u; do [ -s $C/$n ] || curl -sL -o $C/$n "$u"; done; E=$R/video/palja/sets; mkdir -p $E; gh api "repos/$REPO/releases/tags/zoo-sets" -q '.assets[]|.name+" "+.browser_download_url' 2>/dev/null | while read n u; do [ -s $E/$n ] || curl -sL -o $E/$n "$u"; done; echo "무대 $(ls $E | wc -l) · 동물 클립 $(ls $C | wc -l)"; echo "소품 $(ls $R/video/palja/props | wc -l)" ;;
job) python3 $X/job.py $S $R/tts/typecast/$J.json; cd $R; git add tts/typecast video/palja; git commit -qm "팔자수첩 목소리 작업 $KEY" --no-renames 2>/dev/null || git commit -qm "팔자수첩 목소리 작업 $KEY" || true; git pull -q --rebase --autostash; git push -q; sleep 5
  gh api -X POST repos/$REPO/actions/workflows/typecast.yml/dispatches -f ref=main -f "inputs[job]=tts/typecast/$J.json"; echo "$J" ;;
fetch) N=$J${3:+_r}; python3 $X/voicecheck.py setup; rm -rf /tmp/r_$N; bash $R/scripts/video/daily.sh fetch $N /tmp/r_$N && python3 $X/voicecheck.py $R/tts/typecast/$N.json /tmp/r_$N --pick /tmp/c_$J ;;
redo) TAKES=4 SEED=50 ONLY="$3" python3 $X/job.py $S $R/tts/typecast/${J}_r.json; cd $R; git add tts/typecast video/palja; git commit -qm "소곤수첩 목소리 다시 $KEY"; git pull -q --rebase --autostash; git push -q; sleep 5; gh api -X POST repos/$REPO/actions/workflows/typecast.yml/dispatches -f ref=main -f "inputs[job]=tts/typecast/${J}_r.json"; echo "다시 읽기 $KEY: $3" ;;
check) # 촬영 전 점검(렌더 없음, 샷마다 2~3분, 두 개씩): 손이 머리를 뚫는지·얼굴이 가렸는지·화면 밖으로 잘렸는지
  cd $R; python3 $X/palja.py $S /tmp/c_$J $OUTV/palja-$KEY.mp4 shots; F=$R/video/palja/film/$KEY.json; N=$(python3 -c "import json;print(len(json.load(open('$F'))))"); cd kit/zoo; rm -f /tmp/chk_$KEY; seq 0 $((N-1)) | xargs -P2 -I{} sh -c "python3 shotcheck.py $F {} | head -1" | sort -V | tee /tmp/chk_$KEY.txt; if grep -qE '문제|실패' /tmp/chk_$KEY.txt; then echo '고친 뒤 다시 check'; else md5sum < $F > /tmp/chk_$KEY; echo 통과; fi ;;
shoot) # 점검을 통과한 촬영 목록만 찍는다. 그림을 직접 보고 헛경고로 확인했을 때만 FORCE=1
  cd $R; python3 $X/palja.py $S /tmp/c_$J $OUTV/palja-$KEY.mp4 shots; [[ ${FORCE:-0} == 1 || $(cat /tmp/chk_$KEY 2>/dev/null) == $(md5sum < video/palja/film/$KEY.json) ]] || { echo "먼저 palja.sh check $KEY"; exit 3; }; git add video/palja; git commit -qm "소곤수첩 촬영 목록 $KEY" || true; git pull -q --rebase --autostash; git push -q; sleep 5; gh api -X POST repos/$REPO/actions/workflows/zoo-film.yml/dispatches -f ref=main -f "inputs[key]=$KEY" -f "inputs[only]=${3:-all}" -f 'inputs[test]=0'; echo "촬영 요청 $KEY" ;;
film) F=$R/video/palja/filmed; mkdir -p $F; gh api repos/$REPO/releases/tags/zoo-film -q '.assets[]|.name+" "+.browser_download_url' | grep "^${KEY}_s[0-9]*\.mp4 " | while read n u; do curl -sL -o $F/$n "$u"; done; ls $F | grep -c "^${KEY}_" ;;
still) python3 $X/palja.py $S /tmp/c_$J $OUTV/palja-$KEY.mp4 still $3 ;;
make) python3 $X/fresh.py $S && python3 $X/palja.py $S /tmp/c_$J $OUTV/palja-$KEY.mp4 ;;
queue) # 발행인 2026-12-27: 한 번 올린 편은 다시 올리지 않는다
  cd $R; git pull -q --rebase --autostash; [[ $KEY =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[ab]$ ]] || { echo "막음: 새 판(-v2 등)은 올리지 않는다 $KEY"; exit 1; }
  ! grep -q "palja-$KEY[\"-]" video/wallst/uploaded.json || { echo "막음: 이미 올린 편 $KEY"; exit 1; }
  # 발행인 2026-12-31: 2027-01-04~10 은 하루 1편(아침 a 만)
  PD=${3:0:10}; PD=${PD:-$(TZ=Asia/Seoul date +%F)}; if [[ ! $PD < 2027-01-04 && ! $PD > 2027-01-10 ]]; then [[ $KEY == $PD-a ]] || { echo "막음: 1/4~1/10 은 하루 1편, 그날 아침 편만 올린다 ($KEY, 공개일 $PD)"; exit 1; }; fi
  PA=$3; W=/tmp/pq_$$; cd $R; git fetch -q origin wallst-queue:refs/remotes/origin/wallst-queue; git worktree add -q --detach $W origin/wallst-queue
  D=$W/q/palja-$KEY; mkdir -p $D; cp $OUTV/palja-$KEY.mp4 $D/video.mp4; cp $OUTV/palja-$KEY-thumb.jpg $D/thumb.jpg; cp $S $D/spec.json
  python3 -c "import json;json.dump({'key':'palja-$KEY','publish_at':'$PA'},open('$D/job.json','w'))"
  (cd $W; git add -A q; git commit -qm "대기 palja-$KEY"; git push -q origin HEAD:wallst-queue); git worktree remove --force $W
  gh api -X POST repos/$REPO/actions/workflows/wallst-upload.yml/dispatches -f ref=main -f 'inputs[mode]=upload'; echo "업로드 요청 palja-$KEY ${PA:-바로 공개}" ;;
esac
