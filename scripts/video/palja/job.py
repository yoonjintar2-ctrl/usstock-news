"""대본 → 타입캐스트 작업 파일. python3 job.py 대본.json OUT.json"""
import json, os, sys
VOICE = dict(voice='tc_65435f8ebcdf44d6ed8d5acb', model='ssfm-v31', emotion='toneup', tempo=1.0)   # 기본 성우: 타입캐스트 혜지(2026-12-25 발행인 선택)
TK = int(os.environ.get('TAKES', 2)); ONLY = os.environ.get('ONLY', '').split()   # 줄마다 두 번 읽혀 또렷한 것을 고른다. ONLY='s00_0_c1 s03_1_c1' 이면 그 줄만
s = json.load(open(sys.argv[1], encoding='utf-8')); it = []
q = s['scenes'][-1].get('ask') or {}                                          # 발행인 2027-01-02: 끝은 수첩 종이 + 양자택일 질문
if not s.get('noask') and not all(q.get(k) for k in 'qab'): sys.exit('!! 마지막 장면에 수첩 질문(ask: q·a·b)이 없음 — docs/RUNBOOK_PALJA.md 맨 위')
for i, c in enumerate(s['scenes']):
    for j, (d, n) in enumerate(c['lines']):
        if d.count('|') != n.count('|'): sys.exit(f'!! 조각 수가 다름: {d} / {n}')
        if ONLY and f's{i:02d}_{j}_c1' not in ONLY: continue
        for k in range(TK): it.append(dict(id=f's{i:02d}_{j}_c1' + (f'__{k + 1}' if TK > 1 else ''), text=' '.join(n.replace('|', ' ').replace("'", '').split()), gen={}, tc=dict(seed=100 + k * 7 + int(os.environ.get('SEED', 0)))))
json.dump(dict(name=os.path.basename(sys.argv[2])[:-5], mode='clone', tc=s.get('voice') or VOICE, items=it), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(it), '줄', sum(len(x['text']) for x in it), '자')
