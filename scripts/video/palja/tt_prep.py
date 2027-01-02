#!/usr/bin/env python3
"""소곤수첩 틱톡 게재 준비(발행인 2027-01-01). 절차: docs/RUNBOOK_PALJA_TIKTOK.md
python3 scripts/video/palja/tt_prep.py            → 유튜브에 공개됐거나 12분 안에 공개될 편 중 틱톡에 없는 것 하나를 받아 조각과 설명을 만든다(발행인 2027-01-02: 유튜브와 항상 같이, 같은 시각)
python3 scripts/video/palja/tt_prep.py get KEY    → 지정한 편을 준비(발행인이 따로 부탁한 때만)
python3 scripts/video/palja/tt_prep.py done KEY   → 게시 확인 뒤 video/palja/tiktok.json 에 기록"""
import datetime, json, os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); LOG = f'{R}/video/palja/tiktok.json'; Q = 'refs/remotes/origin/wallst-queue'
# 올리지 않는 편: 띠·연금은 '내년'이라는 말이 2027년에 틀림, 12/28 아침 이전은 옛 그림
SKIP = {'2026-12-28-a', '2026-12-30-a'}; FIRST = '2027-01-02-b'
L = json.load(open(LOG)) if os.path.exists(LOG) else []; KST = datetime.timezone(datetime.timedelta(hours=9)); now = datetime.datetime.now(KST)
def g(*a): return subprocess.run(['git', '-C', R, *a], capture_output=True)
if sys.argv[1:2] == ['done']:
    k = sys.argv[2]
    if not any(x['key'] == k for x in L): L.append(dict(key=k, at=now.isoformat(timespec='minutes'))); json.dump(L, open(LOG, 'w'), ensure_ascii=False, indent=1)
    print('기록함', k); sys.exit(0)
ONE = sys.argv[2] if sys.argv[1:2] == ['get'] else None
if ONE and any(x['key'] == ONE for x in L): sys.exit(f'이미 틱톡에 올림 {ONE}')
done = {x['key'] for x in L}; C = []
for x in json.load(open(f'{R}/video/wallst/uploaded.json')):
    k = x['key'].replace('palja-', '')
    if not x['key'].startswith('palja-') or not re.fullmatch(r'\d{4}-\d\d-\d\d-[ab]', k) or k in done or (k != ONE if ONE else k in SKIP or k < FIRST): continue
    p = x.get('publishAt') or x['at'].replace('Z', '+00:00')
    pub = datetime.datetime.fromisoformat(p).astimezone(KST)
    if now - datetime.timedelta(days=3) <= pub <= now + datetime.timedelta(minutes=12) or k == ONE: C.append((k, x['title'], pub.isoformat(timespec='minutes')))
if not C: sys.exit('올릴 영상이 없음 → 끝낸다')
k, title, pub = min(C)  # 오래 밀린 것부터 한 편씩. 다 올리고 다시 부르면 다음 편이 나온다
subprocess.run(['git', '-C', R, 'fetch', '-q', 'origin', f'wallst-queue:{Q}'], check=True); n = f'q/palja-{k}/video.mp4'
c = g('log', Q, '--diff-filter=AM', '--format=%H', '-1', '--', n).stdout.decode().strip()
if not c: sys.exit(f'영상 파일을 찾지 못함 {k} → 보고하고 끝낸다')
W = f'/home/claude/ttp/{k}-{now:%H%M%S}'; os.makedirs(W); open(f'{W}/src.mp4', 'wb').write(g('show', f'{c}:{n}').stdout)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/src.mp4', '-c:v', 'libx264', '-crf', '23', '-maxrate', '4500k', '-bufsize', '9000k', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', f'{W}/video.mp4'], check=True)
b = open(f'{W}/video.mp4', 'rb').read(); ch = []
for i in range(0, len(b), 3_500_000): f = f'{W}/ttc_{i // 3_500_000:02d}'; open(f, 'wb').write(b[i:i + 3_500_000]); ch.append(f)
J = dict(key=k, publish_at=pub, bytes=len(b), chunks=ch, caption=re.sub(r'\s*#\S+', '', title).strip(), tags=[t for t in re.findall(r'#\S+', title) if t.lower() != '#shorts'][:4])
json.dump(J, open('/home/claude/ttp/job.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(J, ensure_ascii=False, indent=1))
