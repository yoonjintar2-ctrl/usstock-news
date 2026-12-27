#!/usr/bin/env python3
"""12/25: 검색을 덜 해 놓고 '이유를 짚은 보도가 없다'고 말하는 것을 막는다. python3 check_reason.py <대본.json>... → 걸리면 exit 7"""
import json, re, sys, os
BAD = re.compile(r'(이유|원인|까닭|배경)[^.?!\n]{0,25}(없|못 찾|못했|모르|모릅|안 나왔|불분명|뚜렷하지|확인되지)|뚜렷한 (이유|원인)[^.?!\n]{0,8}없')
def walk(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
bad = 0
for f in sys.argv[1:]:
    if not os.path.exists(f): continue
    d = json.load(open(f))
    for t in walk([d.get('scenes', []), d.get('title', ''), d.get('description', '')]):
        for s in re.split(r'(?<=[.?!])\s|\n', t):
            if BAD.search(s) and '단정' not in s:   # '하나로 단정할 수 없다'는 고지문은 괜찮다
                bad += 1; print(f'✗ {f}: {s.strip()}')
end = 0
for f in sys.argv[1:]:                                    # 12/27: 요약은 뚝 끊는다 — 마무리 장면·인사 금지(12/28 대본부터)
    if not os.path.exists(f): continue
    d = json.load(open(f))
    if d.get('kind') != 'summary' or d.get('date', '') < '2026-12-28' or not d.get('scenes'): continue
    L = d['scenes'][-1]; last = (L.get('lines') or [''])[-1]
    if any(s.get('kind') == 'outro' for s in d['scenes']) or re.search(r'구독|댓글|내일도|투자 판단|점심 열두', ' '.join(L.get('lines') or [])):
        end = 1; print(f'✗ {f}: 끝에 마무리 말이 있다 — "{last}"\n→ PROMPT 규칙 I: outro 장면을 지우고 가장 센 한 줄에서 끝낸다. 질문·구독·점심 안내는 설명란으로.')
if end and not bad: sys.exit(7)
if bad:
    print("→ '이유 없음'은 말하지 않는다. PROMPT '업종·지수도 이유를 찾는다' 순서로 다시 검색해 이유를 쓰거나, 그래도 없으면 그 문장을 빼고 숫자만 말한다."); sys.exit(7)
print('이유 문구 점검 OK')
