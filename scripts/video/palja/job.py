"""대본 → 타입캐스트 작업 파일. python3 job.py 대본.json OUT.json"""
import json, os, sys
VOICE = dict(voice='tc_65435f8ebcdf44d6ed8d5acb', model='ssfm-v31', emotion='toneup', tempo=1.0)   # 기본 성우: 타입캐스트 혜지(2026-12-25 발행인 선택)
# 배역 성우(2027-01-02 경쟁 쇼츠 분석: 터진 사연은 인물이 직접 싸운다). 대본: "cast_voice":{"아들":"son"}, 줄마다 who 에 그 이름. 감정은 "emo":{"줄 번호":"angry"}
TROUPE = dict(mom='tc_60ad0841061ee28740ec2e1c', mil='tc_6059db64e2d12a32cce1b0c7', wife='tc_6a21054564d676539427427e', wife2='tc_694b51e6dc12c8f4ec1a959c', son='tc_657139d23be20e08b0e92bae', man='tc_694395d43f2c8d9d43e9a897', man2='tc_681c180fcc90c099ccc79aeb', grandpa='tc_675a73eb789ff3ea6cc80235')
TK = int(os.environ.get('TAKES', 2)); ONLY = os.environ.get('ONLY', '').split()   # 줄마다 두 번 읽혀 또렷한 것을 고른다. ONLY='s00_0_c1 s03_1_c1' 이면 그 줄만
s = json.load(open(sys.argv[1], encoding='utf-8')); it = []
q = s['scenes'][-1].get('ask') or {}                                          # 발행인 2027-01-02: 끝은 수첩 종이 + 양자택일 질문
if not s.get('noask') and not all(q.get(k) for k in 'qab'): sys.exit('!! 마지막 장면에 수첩 질문(ask: q·a·b)이 없음 — docs/RUNBOOK_PALJA.md 맨 위')
L = [(c, j, d) for c in s['scenes'][:-1] for j, (d, n) in enumerate(c['lines'])]; talk = [1 if str(j) in c.get('who', {}) else 0 for c, j, d in L]
if not s.get('info'):                                                        # 꿈·덕담·목록만 "info":1 로 뺀다
    if sum(talk) < .6 * len(talk): sys.exit(f'!! 인물 대사가 {sum(talk)}/{len(talk)}줄 — 60% 이상이어야 한다(RUNBOOK_PALJA 터지는 틀). 해설을 대사로 바꾼다')
    if not talk[0]: sys.exit('!! 첫 줄이 인물의 대사가 아님 — 싸움 한복판의 한마디로 연다')
    if any(c.get('rows') for c in s['scenes']): sys.exit('!! 사연 중간에 설명표(rows) 금지 — 설명란으로 옮긴다')
CV = s.get('cast_voice', {}); miss = {w for c in s['scenes'] for w in c.get('who', {}).values()} - set(CV)
if miss: sys.exit(f'!! 성우가 없는 인물 {miss} — cast_voice 에 적는다: {list(TROUPE)}')
for i, c in enumerate(s['scenes']):
    for j, (d, n) in enumerate(c['lines']):
        if d.count('|') != n.count('|'): sys.exit(f'!! 조각 수가 다름: {d} / {n}')
        if ONLY and f's{i:02d}_{j}_c1' not in ONLY: continue
        for k in range(TK): it.append(dict(id=f's{i:02d}_{j}_c1' + (f'__{k + 1}' if TK > 1 else ''), text=' '.join(n.replace('|', ' ').replace("'", '').split()), gen={}, tc=dict(seed=100 + k * 7 + int(os.environ.get('SEED', 0)), **(dict(voice=TROUPE.get(CV[c['who'][str(j)]], CV[c['who'][str(j)]]), emotion=c.get('emo', {}).get(str(j), 'normal')) if str(j) in c.get('who', {}) else {}))))
json.dump(dict(name=os.path.basename(sys.argv[2])[:-5], mode='clone', tc=s.get('voice') or VOICE, items=it), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(it), '줄', sum(len(x['text']) for x in it), '자')
