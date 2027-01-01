#!/usr/bin/env python3
"""틱톡 게재 준비(2027-01-01 발행인: "다시 틱톡에도 게재, 크롬 인 클로드 방식").
python3 scripts/video/tt_prep.py [D]      → 오늘 유튜브에 공개된 아침(일요일은 개념) 영상을 받아 조각과 설명을 만든다. 없거나 이미 올렸으면 그렇게 말하고 끝
python3 scripts/video/tt_prep.py done KEY → 게시 확인 뒤 video/tiktok.json 에 기록"""
import datetime, glob, json, os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); LOG = f'{R}/video/tiktok.json'; W = '/home/claude/tt'
L = json.load(open(LOG)) if os.path.exists(LOG) else []
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
if sys.argv[1:2] == ['done']:
    k = sys.argv[2]
    if not any(x['key'] == k for x in L): L.append(dict(key=k, at=now.isoformat(timespec='minutes'))); json.dump(L, open(LOG, 'w'), ensure_ascii=False, indent=1)
    print('기록함', k); sys.exit(0)
D = sys.argv[1] if len(sys.argv) > 1 else now.date().isoformat()
if D < '2027-01-02': sys.exit('건너뜀: 1/2 영상부터 올린다(1/1 영상은 연간 상승률 숫자가 틀려 틱톡에 올리지 않는다)')
U = {x['key']: x for x in json.load(open(f'{R}/video/uploaded.json'))}; K = next((f'{D}:{k}' for k in ('summary', 'concept') if f'{D}:{k}' in U), None)
if not K: sys.exit('아직 유튜브에 올라간 영상이 없음 → 이번에는 끝낸다(다음 실행에서 다시 본다)')
if any(x['key'] == K for x in L): sys.exit(f'이미 틱톡에 올림 {K} → 끝낸다')
subprocess.run(['git', '-C', R, 'fetch', '-q', 'origin', 'vid-week'], check=True); os.makedirs(W, exist_ok=True)
for f in glob.glob(f'{W}/*'): os.remove(f)
n = K.replace(':', '_') + '.mp4'; b = subprocess.run(['git', '-C', R, 'show', f'origin/vid-week:{n}'], capture_output=True)
if b.returncode: sys.exit(f'영상 파일이 아직 없음 {n} → 다음 실행에서 다시')
C = [b.stdout[i:i + 3_500_000] for i in range(0, len(b.stdout), 3_500_000)]
for i, c in enumerate(C): open(f'{W}/ttc_{i:02d}', 'wb').write(c)
t = U[K]['title']; tags = [x for x in re.findall(r'#\S+', t) if x.lower() != '#shorts']
for x in ('#미국주식', '#미장', '#주식'):
    if x not in tags and len(tags) < 4: tags.append(x)
cap = re.sub(r'\s*#\S+', '', t).strip() + ' (투자 권유 아님)'
json.dump(dict(key=K, file=n, bytes=len(b.stdout), chunks=[f'{W}/ttc_{i:02d}' for i in range(len(C))], caption=cap, tags=tags[:4]), open(f'{W}/job.json', 'w'), ensure_ascii=False, indent=1); print(open(f'{W}/job.json').read())
