#!/usr/bin/env python3
"""12/30 발행인: 오전·오후가 같은 얘기 금지, 점심은 한 가지 심층. python3 check_deep.py 2026-12-31 → 걸리면 exit 8"""
import json, re, sys, os, datetime as dt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); D = sys.argv[1]
if D < '2026-12-31': print('심층 점검: 옛 대본'); sys.exit(0)
day = dt.date.fromisoformat(D); load = lambda f: json.load(open(f)) if os.path.exists(f) else None
S = lambda d: load(f'{R}/video/{d}.json'); T = lambda d: load(f'{R}/video/top/{d}.json') or load(f'{R}/video/top/{d}-concept.json')
LANES = {'AI논쟁', '연준금리', '월가사람', '기업전략', '정책지정학', '심리역사', '상품구조', '내돈', '반도체'}
MEM = r'샌디스크|마이크론|웨스턴디지털|씨게이트|하이닉스|삼성전자|메모리|디램|낸드|HBM|에이치비엠'; CHIP = MEM + r'|반도체|엔비디아|AMD|브로드컴|칩'
NAMES = MEM.split('|') + ['엔비디아', '테슬라', '애플', '마이크로소프트', '구글', '알파벳', '아마존', '메타', '팔란티어', '브로드컴', 'AMD', '인텔', '아이온큐', '오라클', '넷플릭스', '앤트로픽', '스페이스X', '오픈AI', '코인베이스', '스트래티지', '비트코인', '다우', '나스닥', '유가', '금리', '회의록', '관세']
def text(j): return ' '.join((l[1] if isinstance(l, list) else l) for s in j['scenes'] for l in s.get('lines', []))
bad = []; s, t = S(D), T(D)
if len(sys.argv) > 2: t = load(sys.argv[2])   # 본보기·초안 따로 점검
if t:
    n = len(text(t)); lane = t.get('lane')
    if lane not in LANES: bad.append(f'점심 lane 이 없거나 틀림({lane}) — {sorted(LANES)}')
    if not 470 <= n <= 680: bad.append(f'점심 내레이션 {n}자 — 500~640자, 완성 70~90초(얕거나 너무 김)')
    if len(t['scenes']) < 9: bad.append(f"점심 장면 {len(t['scenes'])}개 — 9개 이상")
    if not str(t.get('question', '')).strip().endswith('?'): bad.append('점심 question(질문 한 문장)이 없음')
    if len(t.get('facts', [])) < 3: bad.append('점심 facts(아침에 없던 사실) 3개 미만')
    if len([u for u in t.get('read', []) if str(u).startswith('http')]) < 2: bad.append('점심 read(본문을 읽은 주소) 2개 미만')
    if re.search(r'미장 이슈｜', t['title']): bad.append("점심 제목이 옛 틀 'MM/DD 미장 이슈｜'")
    past = [(i, T((day - dt.timedelta(i)).isoformat())) for i in range(1, 8)]
    if lane and any(p and i <= 3 and p.get('lane') == lane for i, p in past): bad.append(f'점심 분야 {lane} 를 3일 안에 이미 씀')
    if lane == '반도체' and any(p and (p.get('lane') == '반도체' or (not p.get('lane') and re.search(CHIP, p['title']))) for i, p in past): bad.append('반도체 점심은 7일에 1편까지')
    if lane != '반도체' and re.search(CHIP, t['title'].split('#')[0]): bad.append('제목은 반도체인데 lane 이 다름')
if s and t:
    h = lambda j: {k for k in NAMES if k in j['title'].split('#')[0]}
    both = h(s) & h(t)
    if both: bad.append(f'아침·점심 제목이 같은 대상: {sorted(both)}')
    g = lambda x: {x[i:i + 9] for i in range(len(x) - 8)}
    a, b = g(re.sub(r'\W', '', text(s))), g(re.sub(r'\W', '', text(t)))
    if b and len(a & b) / len(b) > .10: bad.append(f'아침·점심 문장이 {100 * len(a & b) / len(b):.0f}% 겹침')
if s:
    y = S((day - dt.timedelta(1)).isoformat()) or S((day - dt.timedelta(2)).isoformat()); st = s['title'].split('#')[0]
    if y and re.search(MEM, st) and re.search(MEM, y['title'].split('#')[0]) and not s.get('mem_ok'): bad.append('아침 제목이 이틀 연속 메모리 — 다른 1위로(±7% 이상·실적 날이면 "mem_ok": "이유")')
    k = [x for x in s['scenes'] if x.get('kind') == 'story' and re.search(CHIP, ' '.join(x.get('lines', [])))]
    m = [x for x in s['scenes'] if x.get('kind') == 'story']
    if len(m) >= 3 and len(k) > len(m) / 2 and not s.get('mem_ok'): bad.append(f'아침 꼭지 {len(m)}개 중 {len(k)}개가 반도체 — 다른 업종·정책·사람 이야기로 바꾸기')
if bad: print('\n'.join('✗ ' + b for b in bad)); print("→ docs/PROMPT.md 'J'·'K' 를 다시 읽고 주제부터 고친다."); sys.exit(8)
print('심층·겹침 점검 OK')
