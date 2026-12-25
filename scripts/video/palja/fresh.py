"""그림 재탕 검사(2026-12-25 발행인: 이미지 재탕 금지). python3 fresh.py 대본.json → 앞서 나간 편과 겹치는 그림·촬영본·큰 소품이 있으면 멈춘다"""
import glob, json, os, sys
D = os.path.dirname(os.path.abspath(sys.argv[1])); K = os.path.basename(sys.argv[1])[:-5]
def used(d, k):
    o = {}
    for i, s in enumerate(d['scenes'] + [d['thumb']]):
        if s.get('img'): o['그림 ' + s['img']] = i
        for q in (s.get('shots') or []):
            if q.get('img'): o['그림 ' + q['img']] = i
        for q in (s.get('cast') or []) if not s.get('shots') else []:
            if q.get('c') and q.get('a'): o[f"클립 {q['c']}_{q['a']}"] = i
        for q in (s.get('props') or []):
            if q.get('s', 0) >= 380: o['소품 ' + q['e']] = i
    return o
def order(k): return '2026-12-25-z' if k.startswith('sample') else k
me = used(json.load(open(sys.argv[1], encoding='utf-8')), K); bad = []
for f in sorted(glob.glob(D + '/*.json')):
    k = os.path.basename(f)[:-5]
    if k == K or order(k) >= order(K): continue
    try: u = used(json.load(open(f, encoding='utf-8')), k)
    except Exception: continue
    bad += [f'{x} ({me[x]}번 장면) ← {k}' for x in me if x in u]
if bad: print('!! 재탕'); print('\n'.join(bad)); sys.exit(1)
print('재탕 없음')
