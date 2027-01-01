#!/usr/bin/env python3
"""12/30 발행인: 아침 = 마감 총정리(오선 게시물처럼 다 들어가게). python3 check_wrap.py D [대본] → 빠지면 exit 9"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); D = sys.argv[1]
if D < '2026-12-31': print('총정리 점검: 옛 대본'); sys.exit(0)
p = sys.argv[2] if len(sys.argv) > 2 else f'{R}/video/{D}.json'
if not os.path.exists(p): print('총정리 점검: 아침 대본 없음(일요일)'); sys.exit(0)
V = json.load(open(p)); W = json.load(open(f'{R}/data/wrap.json')) if os.path.exists(f'{R}/data/wrap.json') else {}
closed = V.get('market_closed'); bad = []; S = V['scenes']; part = {s.get('part'): s for s in S}
say = ' '.join(x for s in S for x in s.get('lines', [])); allt = json.dumps(S, ensure_ascii=False)
need = ['왜', '큰일', '지도', '종목', '정책', '한마디', '지수', '금리원자재', '지표', '일정', '끝']
if closed: need = ['왜', '정책', '금리원자재', '일정', '끝']      # 휴장 다음 날
for k in need:
    if k not in part: bad.append(f'"part": "{k}" 장면이 없음')
n = len(say)
if not (500 if closed else 850) <= n <= 1140: bad.append(f'아침 내레이션 {n}자 — 850~1,080자(완성 2분 10초~2분 40초)')
if V.get('variant') != 'full': bad.append('variant 는 full')
if not closed:
    if len((part.get('지수') or {}).get('board', [])) < 5: bad.append('지수 숫자판 5줄 미만')
    m = json.dumps((part.get('금리원자재') or {}).get('board', []), ensure_ascii=False)
    for k in ('2년', '10년', '달러', '금', '유가', '천연가스'):
        if k not in m and not any(k in x for x in W.get('missing', [])): bad.append(f'금리·원자재 숫자판에 {k} 없음')
    if len((part.get('종목') or {}).get('items', [])) < 4: bad.append('종목 4개 미만(각각 이유와 함께)')
    if len((part.get('한마디') or {}).get('items', [])) < 2: bad.append('월가 한마디 2명 미만(실제 발언만, 출처는 노트)')
    for g in W.get('signals', []):
        if g['key'] not in allt and g['key'] not in str(V.get('skip_signal', '')): bad.append(f"놓친 신호: {g['text']} — 넣거나 skip_signal 에 이유")
c = V.get('cross', [])
if len(c) < 6: bad.append('cross(다른 마감 기사 3곳의 큰 소식 6개 이상 대조)가 없음')
if len({x.get('src') for x in c}) < 3: bad.append('cross 의 출처가 3곳 미만')
for x in c:
    if not x.get('in') and not x.get('why'): bad.append(f"큰 소식을 뺀 이유가 없음: {x.get('news')}")
wd = json.load(open(f'{R}/data/wrap.json')) if os.path.exists(f'{R}/data/wrap.json') else {}
yr = {p['name']: float(p['올해'].rstrip('%')) for p in wd.get('period', []) if p.get('올해')}
for s in S:
    tx = ' '.join(s['lines']) + ' ' + ' '.join(' '.join(map(str, i)) for i in s.get('items') or [])
    if wd.get('session', '') >= '2026-12-31' and re.search(r'성적표|연간|한 해 동안|올해 들어', tx + s.get('head', '')):
        for n, v in yr.items():
            m = re.search(re.escape(n) + r'[은는이가,: ]*\s*[▲▼+-]?\s*(\d+(?:\.\d+)?)%', tx)
            if m and abs(float(m[1]) - abs(v)) > .15: bad.append(f'연간 등락 {n} {m[1]}% — 우리 종가 계산은 {v:+.1f}% (장중 기사 숫자를 쓰지 않는다)')
if sum(' '.join(s['lines']).count('장중') for s in S) >= 2: bad.append("내레이션에 '장중' 숫자가 둘 이상 — 마감 총정리는 종가로 말한다(장중은 뒤집힌 날 한 번만)")
ax = V.get('axes', {})
if not closed:
    for k in ('정책의회', '전쟁외교_후속', '메모리6종_이유', 'AI계약_자금', '투자의견_공매도', '수사_해킹_소송', '지표결과', '기간기록', '연준_인상확률', '업종_폭', '암호화폐'):
        if not str(ax.get(k, '')).strip(): bad.append(f"axes.{k} 를 찾아보지 않음(없었으면 '없음'이라고 적는다)")
if V.get('layout') != 'photo': bad.append('"layout": "photo" 가 없음 — 3D 신문 화면(docs/NEWS3D.md)')
ps = [q for s in S for q in ([s['pic']] if isinstance(s.get('pic'), str) else s.get('pic') or [])]
if len(set(ps)) < (4 if closed else 7): bad.append(f'3D 사진 {len(set(ps))}가지 — 표지 포함 서로 다른 그림 7가지 이상')
for s in S:
    if s.get('part') == '지도' and not (s.get('treemap') and s.get('focus')): bad.append('지도 장면에 "treemap": true 와 줄마다 강조할 "focus" 가 없음')
    if not s.get('board') and not s.get('treemap') and not s.get('pic'): bad.append(f"사진 없는 장면: {s.get('head')}")
if bad: print('\n'.join('✗ ' + b for b in bad)); print("→ docs/PROMPT.md 'L. 아침 = 마감 총정리'"); sys.exit(9)
print('총정리 점검 OK', n, '자')
