#!/usr/bin/env python3
"""소곤수첩 틱톡 게재 준비(발행인 2027-01-01). 절차: docs/RUNBOOK_PALJA_TIKTOK.md
python3 scripts/video/palja/tt_prep.py            → 유튜브에 공개됐고 틱톡에 안 올린 최근 편 중 조회수가 가장 높은 것 하나를 받아 조각과 설명을 만든다
python3 scripts/video/palja/tt_prep.py get KEY    → 지정한 편을 준비(발행인이 따로 부탁한 때만)
python3 scripts/video/palja/tt_prep.py done KEY   → 게시 확인 뒤 video/palja/tiktok.json 에 기록"""
import datetime, json, os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); LOG = f'{R}/video/palja/tiktok.json'; Q = 'refs/remotes/origin/wallst-queue'
# 올리지 않는 편: 띠·연금은 '내년'이라는 말이 2027년에 틀림, 12/28 아침 이전은 옛 그림
SKIP = {'2026-12-28-a', '2026-12-30-a'}; FIRST = '2026-12-28-b'
L = json.load(open(LOG)) if os.path.exists(LOG) else []; KST = datetime.timezone(datetime.timedelta(hours=9)); now = datetime.datetime.now(KST)
def g(*a): return subprocess.run(['git', '-C', R, *a], capture_output=True)
if sys.argv[1:2] == ['done']:
    k = sys.argv[2]
    if not any(x['key'] == k for x in L): L.append(dict(key=k, at=now.isoformat(timespec='minutes'))); json.dump(L, open(LOG, 'w'), ensure_ascii=False, indent=1)
    print('기록함', k); sys.exit(0)
ONE = sys.argv[2] if sys.argv[1:2] == ['get'] else None
if ONE and any(x['key'] == ONE for x in L): sys.exit(f'이미 틱톡에 올림 {ONE}')
if not ONE and any(x['at'][:10] == now.date().isoformat() for x in L): sys.exit('오늘은 이미 한 편 올림 → 끝낸다')
done = {x['key'] for x in L}; C = []
for x in json.load(open(f'{R}/video/wallst/uploaded.json')):
    k = x['key'].replace('palja-', '')
    if not x['key'].startswith('palja-') or not re.fullmatch(r'\d{4}-\d\d-\d\d-[ab]', k) or k in done or (k != ONE if ONE else k in SKIP or k < FIRST): continue
    p = x.get('publishAt') or x['at'].replace('Z', '+00:00')
    if datetime.datetime.fromisoformat(p) <= now: C.append((k, x['title']))
if not C: sys.exit('올릴 영상이 없음 → 끝낸다')
# 최근 나흘 편 중 유튜브 조회수가 가장 높은 것(2027-01-02: '가장 새 것'으로 하면 저녁 편에 밀려 잘된 아침 편이 빠졌다). 없으면 가장 새 것
V = {}
try:
    for e in json.load(open(f'{R}/data/palja_stats.json'))['videos'].values(): V[e['title'].strip()] = (e.get('log') or e.get('points') or [[0, 0]])[-1][1]
except Exception as x: print('조회수 자료를 못 읽음 → 가장 새 것으로', x, file=sys.stderr)
views = lambda t: next((v for n, v in V.items() if n[:25] == t.strip()[:25]), 0)
lim = (now - datetime.timedelta(days=4)).date().isoformat(); N = [c for c in C if c[0] >= lim]
k, title = max(N, key=lambda c: (views(c[1]), c[0])) if N else max(C)
subprocess.run(['git', '-C', R, 'fetch', '-q', 'origin', f'wallst-queue:{Q}'], check=True); n = f'q/palja-{k}/video.mp4'
c = g('log', Q, '--diff-filter=AM', '--format=%H', '-1', '--', n).stdout.decode().strip()
if not c: sys.exit(f'영상 파일을 찾지 못함 {k} → 보고하고 끝낸다')
W = f'/home/claude/ttp/{k}-{now:%H%M%S}'; os.makedirs(W); open(f'{W}/src.mp4', 'wb').write(g('show', f'{c}:{n}').stdout)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/src.mp4', '-c:v', 'libx264', '-crf', '23', '-maxrate', '4500k', '-bufsize', '9000k', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', f'{W}/video.mp4'], check=True)
b = open(f'{W}/video.mp4', 'rb').read(); ch = []
for i in range(0, len(b), 3_500_000): f = f'{W}/ttc_{i // 3_500_000:02d}'; open(f, 'wb').write(b[i:i + 3_500_000]); ch.append(f)
J = dict(key=k, bytes=len(b), chunks=ch, caption=re.sub(r'\s*#\S+', '', title).strip(), tags=[t for t in re.findall(r'#\S+', title) if t.lower() != '#shorts'][:4])
json.dump(J, open('/home/claude/ttp/job.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(J, ensure_ascii=False, indent=1))
